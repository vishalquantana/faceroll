"""Face routes: list faces for photo, tag face with person."""
from __future__ import annotations

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import settings
from app.database import get_db
from app.main import get_current_user
from app.models import FaceResponse, TagFaceRequest

router = APIRouter(tags=["faces"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


def _row_to_face(row) -> FaceResponse:
    return FaceResponse(
        id=row["id"],
        photo_id=row["photo_id"],
        person_id=row["person_id"],
        bbox_x=row["bbox_x"],
        bbox_y=row["bbox_y"],
        bbox_w=row["bbox_w"],
        bbox_h=row["bbox_h"],
        thumbnail_path=row["thumbnail_path"],
        detection_confidence=row["detection_confidence"],
        quality_score=row["quality_score"],
        pose_yaw=row["pose_yaw"],
        pose_pitch=row["pose_pitch"],
        pose_roll=row["pose_roll"],
        cluster_id=row["cluster_id"],
    )


@router.get("/api/photos/{photo_id}/faces", response_model=List[FaceResponse])
def get_faces_for_photo(
    photo_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    photo = db.execute("SELECT id FROM photos WHERE id=?", (photo_id,)).fetchone()
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")
    rows = db.execute("SELECT * FROM faces WHERE photo_id=?", (photo_id,)).fetchall()
    return [_row_to_face(r) for r in rows]


@router.post("/api/faces/{face_id}/tag", response_model=FaceResponse)
def tag_face(
    face_id: int,
    body: TagFaceRequest,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    face = db.execute("SELECT * FROM faces WHERE id=?", (face_id,)).fetchone()
    if not face:
        raise HTTPException(status_code=404, detail="Face not found")

    person_id = body.person_id
    person = db.execute("SELECT * FROM persons WHERE id=?", (person_id,)).fetchone()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")

    # Update face with person
    db.execute("UPDATE faces SET person_id=? WHERE id=?", (person_id, face_id))
    db.commit()

    # Update profile photo if this face has better quality
    if face["quality_score"] is not None:
        current_profile_id = person["profile_face_id"]
        should_update_profile = False
        if current_profile_id is None:
            should_update_profile = True
        else:
            current_profile = db.execute(
                "SELECT quality_score FROM faces WHERE id=?", (current_profile_id,)
            ).fetchone()
            if current_profile is None or (
                current_profile["quality_score"] is None or
                face["quality_score"] > current_profile["quality_score"]
            ):
                should_update_profile = True

        if should_update_profile:
            db.execute(
                "UPDATE persons SET profile_face_id=?, updated_at=datetime('now') WHERE id=?",
                (face_id, person_id),
            )
            db.commit()

    # Update representative embedding as mean of all person's embeddings
    all_faces = db.execute(
        "SELECT embedding FROM faces WHERE person_id=? AND embedding IS NOT NULL",
        (person_id,),
    ).fetchall()
    if all_faces:
        import numpy as np
        embeddings = [np.frombuffer(f["embedding"], dtype=np.float32) for f in all_faces]
        mean_emb = np.mean(embeddings, axis=0).astype(np.float32)
        db.execute(
            "UPDATE persons SET representative_embedding=? WHERE id=?",
            (mean_emb.tobytes(), person_id),
        )
        db.commit()

    # Update person_events
    photo = db.execute("SELECT event_id FROM photos WHERE id=?", (face["photo_id"],)).fetchone()
    if photo:
        event_id = photo["event_id"]
        existing_pe = db.execute(
            "SELECT id FROM person_events WHERE person_id=? AND event_id=?",
            (person_id, event_id),
        ).fetchone()
        photo_count = db.execute(
            """SELECT COUNT(DISTINCT f.photo_id) AS cnt
               FROM faces f JOIN photos p ON p.id=f.photo_id
               WHERE f.person_id=? AND p.event_id=?""",
            (person_id, event_id),
        ).fetchone()["cnt"]
        if existing_pe:
            db.execute(
                "UPDATE person_events SET photo_count=?, last_seen_at=datetime('now') WHERE person_id=? AND event_id=?",
                (photo_count, person_id, event_id),
            )
        else:
            db.execute(
                """INSERT INTO person_events (person_id, event_id, photo_count, first_seen_at, last_seen_at)
                   VALUES (?,?,?,datetime('now'),datetime('now'))""",
                (person_id, event_id, photo_count),
            )
        db.commit()

    updated_face = db.execute("SELECT * FROM faces WHERE id=?", (face_id,)).fetchone()
    return _row_to_face(updated_face)
