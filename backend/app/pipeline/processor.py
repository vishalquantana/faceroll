"""Pipeline orchestrator: process_event ties together all pipeline modules."""
from __future__ import annotations

import json
import logging
import os
import shutil
import sqlite3
import tempfile
from typing import List, Optional

from app.config import settings
from app.database import get_db
from app.pipeline.clustering import cluster_faces
from app.pipeline.detector import detect_faces
from app.pipeline.matching import find_matching_person
from app.pipeline.quality import compute_quality_score
from app.pipeline.thumbnails import crop_face_thumbnail
from app.pipeline.video import extract_frames
from app import s3

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def process_event(event_id: int, db_path: str) -> None:
    """Full pipeline for a single event.

    1. Mark event as 'processing'
    2. Fetch all photos for the event
    3. Download from S3 if needed
    4. Handle video files (extract frames → insert as photo rows)
    5. For each photo: detect faces, compute quality, generate thumbnails, persist
    6. Cluster all faces with HDBSCAN
    7. Cross-event match against existing persons
    8. Create new persons from unmatched clusters
    9. Update person_events records
    10. Mark event as 'ready'
    11. Clean up temporary local files
    """
    db = get_db(db_path)
    tmp_dirs: List[str] = []

    try:
        # 1. Status → processing
        db.execute(
            "UPDATE events SET status='processing', updated_at=datetime('now') WHERE id=?",
            (event_id,),
        )
        db.commit()
        logger.info("Event %s: status → processing", event_id)

        # 2. Fetch photos
        photos = db.execute(
            "SELECT * FROM photos WHERE event_id=? AND source_type='photo'",
            (event_id,),
        ).fetchall()

        # 3-4. Download S3 files & handle videos
        all_photo_ids: List[int] = []
        for photo in photos:
            local_path = photo["local_path"]
            s3_key = photo["s3_key"]

            if local_path is None or not os.path.exists(local_path):
                if s3_key:
                    # Download from S3 to a temp dir
                    tmp_dir = tempfile.mkdtemp()
                    tmp_dirs.append(tmp_dir)
                    local_path = os.path.join(tmp_dir, photo["filename"])
                    ok = s3.download_file(s3_key, local_path)
                    if not ok:
                        logger.warning("Could not download %s from S3 – skipping", s3_key)
                        continue
                    db.execute(
                        "UPDATE photos SET local_path=? WHERE id=?",
                        (local_path, photo["id"]),
                    )
                    db.commit()
                else:
                    logger.warning("Photo %s has no local_path and no s3_key – skipping", photo["id"])
                    continue

            ext = os.path.splitext(photo["filename"])[1].lower()
            VIDEO_EXTS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
            if ext in VIDEO_EXTS:
                # Extract video frames and insert as photo rows
                frames_dir = tempfile.mkdtemp()
                tmp_dirs.append(frames_dir)
                frames = extract_frames(local_path, frames_dir, fps=1)
                for frame in frames:
                    cur = db.execute(
                        """INSERT INTO photos
                           (event_id, local_path, filename, source_type, source_video_id)
                           VALUES (?,?,?,?,?)""",
                        (
                            event_id,
                            frame["path"],
                            os.path.basename(frame["path"]),
                            "video_frame",
                            photo["id"],
                        ),
                    )
                    db.commit()
                    all_photo_ids.append(cur.lastrowid)
            else:
                all_photo_ids.append(photo["id"])

        # Refresh photo list to include video frames
        photo_map: dict = {}
        if all_photo_ids:
            placeholders = ",".join("?" * len(all_photo_ids))
            for row in db.execute(
                f"SELECT * FROM photos WHERE id IN ({placeholders})", all_photo_ids
            ).fetchall():
                photo_map[row["id"]] = row

        # 5. Per-photo: detect faces, quality, thumbnails, save
        all_face_ids: List[int] = []
        all_embeddings: List = []

        for photo_id, photo_row in photo_map.items():
            local_path = photo_row["local_path"]
            if local_path is None or not os.path.exists(local_path):
                continue

            _process_single_photo(
                db=db,
                photo_id=photo_id,
                local_path=local_path,
                all_face_ids=all_face_ids,
                all_embeddings=all_embeddings,
            )

        logger.info("Event %s: detected %d faces across %d photos", event_id, len(all_face_ids), len(photo_map))

        # 6. Cluster with HDBSCAN
        if all_face_ids:
            cluster_map = cluster_faces(all_face_ids, all_embeddings, min_cluster_size=2)
            for face_id, cluster_id in cluster_map.items():
                db.execute(
                    "UPDATE faces SET cluster_id=? WHERE id=?",
                    (cluster_id, face_id),
                )
            db.commit()

            # 7-8. Cross-event matching and new person creation
            existing_persons = _load_existing_persons(db)
            cluster_to_person: dict = {}

            # Group faces by cluster
            cluster_faces_map: dict = {}
            for face_id, cluster_id in cluster_map.items():
                if cluster_id < 0:
                    continue  # noise cluster
                cluster_faces_map.setdefault(cluster_id, []).append(face_id)

            for cluster_id, face_ids_in_cluster in cluster_faces_map.items():
                # Compute mean embedding for cluster
                emb_rows = db.execute(
                    "SELECT id, embedding FROM faces WHERE id IN ({})".format(
                        ",".join("?" * len(face_ids_in_cluster))
                    ),
                    face_ids_in_cluster,
                ).fetchall()

                import numpy as np
                embeddings_list = []
                for row in emb_rows:
                    if row["embedding"] is not None:
                        emb = np.frombuffer(row["embedding"], dtype=np.float32)
                        embeddings_list.append(emb)

                if not embeddings_list:
                    continue

                mean_emb = np.mean(embeddings_list, axis=0)

                match = find_matching_person(mean_emb, existing_persons)
                if match["status"] == "auto":
                    person_id = match["person_id"]
                    cluster_to_person[cluster_id] = person_id
                else:
                    # Create new person for unmatched cluster
                    person_id = _create_person_from_cluster(db, cluster_id, event_id, mean_emb)
                    cluster_to_person[cluster_id] = person_id
                    # Add to existing_persons for further matching in same event
                    existing_persons.append({"person_id": person_id, "embedding": mean_emb})

                # Assign person_id to all faces in cluster
                db.execute(
                    "UPDATE faces SET person_id=? WHERE id IN ({})".format(
                        ",".join("?" * len(face_ids_in_cluster))
                    ),
                    [person_id] + face_ids_in_cluster,
                )
                db.commit()

            # 9. Update person_events
            persons_in_event = set(cluster_to_person.values())
            for person_id in persons_in_event:
                _update_person_event(db, person_id, event_id)

        # 10. Status → ready
        db.execute(
            "UPDATE events SET status='ready', updated_at=datetime('now') WHERE id=?",
            (event_id,),
        )
        db.commit()
        logger.info("Event %s: status → ready", event_id)

    except Exception as exc:
        logger.exception("Event %s processing failed: %s", event_id, exc)
        try:
            db.execute(
                "UPDATE events SET status='uploading', updated_at=datetime('now') WHERE id=?",
                (event_id,),
            )
            db.commit()
        except Exception:
            pass
        raise

    finally:
        db.close()
        # 11. Clean up temporary dirs
        _cleanup_local_files(tmp_dirs)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _process_single_photo(
    db: sqlite3.Connection,
    photo_id: int,
    local_path: str,
    all_face_ids: List[int],
    all_embeddings: List,
) -> None:
    """Detect faces in one photo, compute quality & thumbnails, persist to DB."""
    import cv2

    img = cv2.imread(local_path)
    if img is None:
        logger.warning("Could not read image %s", local_path)
        return

    img_h, img_w = img.shape[:2]

    # Update image dimensions on photo record
    db.execute("UPDATE photos SET width=?, height=? WHERE id=?", (img_w, img_h, photo_id))

    faces = detect_faces(local_path)
    for face in faces:
        bbox = face["bbox"]  # (x, y, w, h)
        embedding = face["embedding"]
        confidence = face["confidence"]
        pose = face["pose"]
        yaw, pitch, roll = pose if len(pose) == 3 else (0.0, 0.0, 0.0)

        quality = compute_quality_score(
            confidence=confidence,
            face_w=bbox[2],
            face_h=bbox[3],
            img_w=img_w,
            img_h=img_h,
            yaw=yaw,
            pitch=pitch,
            roll=roll,
        )

        import numpy as np
        emb_blob = embedding.astype(np.float32).tobytes()

        cur = db.execute(
            """INSERT INTO faces
               (photo_id, bbox_x, bbox_y, bbox_w, bbox_h, embedding,
                detection_confidence, quality_score, pose_yaw, pose_pitch, pose_roll)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (
                photo_id,
                float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3]),
                emb_blob,
                confidence,
                quality,
                yaw, pitch, roll,
            ),
        )
        face_id = cur.lastrowid
        db.commit()

        # Generate thumbnail
        try:
            thumb_path = crop_face_thumbnail(
                local_path, bbox, settings.THUMBNAIL_DIR, face_id
            )
            db.execute(
                "UPDATE faces SET thumbnail_path=? WHERE id=?",
                (thumb_path, face_id),
            )
            db.commit()
        except Exception as e:
            logger.warning("Thumbnail failed for face %s: %s", face_id, e)

        all_face_ids.append(face_id)
        all_embeddings.append(embedding)


def _load_existing_persons(db: sqlite3.Connection) -> List[dict]:
    """Load all persons with representative embeddings for cross-event matching."""
    import numpy as np
    rows = db.execute(
        "SELECT id, representative_embedding FROM persons WHERE representative_embedding IS NOT NULL"
    ).fetchall()
    result = []
    for row in rows:
        emb = np.frombuffer(row["representative_embedding"], dtype=np.float32)
        result.append({"person_id": row["id"], "embedding": emb})
    return result


def _create_person_from_cluster(
    db: sqlite3.Connection,
    cluster_id: int,
    event_id: int,
    mean_embedding,
) -> int:
    """Create a new Person row from an unmatched cluster and return person_id."""
    import numpy as np
    name = f"Person {cluster_id} (Event {event_id})"
    emb_blob = mean_embedding.astype(np.float32).tobytes()
    cur = db.execute(
        """INSERT INTO persons (name, category, representative_embedding)
           VALUES (?,?,?)""",
        (name, "attendee", emb_blob),
    )
    db.commit()
    return cur.lastrowid


def _update_person_event(
    db: sqlite3.Connection,
    person_id: int,
    event_id: int,
) -> None:
    """Upsert person_events row with aggregated stats."""
    row = db.execute(
        "SELECT id FROM person_events WHERE person_id=? AND event_id=?",
        (person_id, event_id),
    ).fetchone()

    # Count photos where this person appears
    photo_count_row = db.execute(
        """SELECT COUNT(DISTINCT f.photo_id) AS cnt
           FROM faces f
           JOIN photos p ON p.id = f.photo_id
           WHERE f.person_id=? AND p.event_id=?""",
        (person_id, event_id),
    ).fetchone()
    photo_count = photo_count_row["cnt"] if photo_count_row else 0

    if row:
        db.execute(
            """UPDATE person_events
               SET photo_count=?, last_seen_at=datetime('now')
               WHERE person_id=? AND event_id=?""",
            (photo_count, person_id, event_id),
        )
    else:
        db.execute(
            """INSERT INTO person_events (person_id, event_id, photo_count, first_seen_at, last_seen_at)
               VALUES (?,?,?,datetime('now'),datetime('now'))""",
            (person_id, event_id, photo_count),
        )
    db.commit()


def _cleanup_local_files(tmp_dirs: List[str]) -> None:
    """Remove temporary directories created during processing."""
    for d in tmp_dirs:
        try:
            shutil.rmtree(d, ignore_errors=True)
        except Exception as e:
            logger.warning("Cleanup failed for %s: %s", d, e)
