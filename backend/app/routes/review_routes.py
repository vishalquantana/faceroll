"""Review queue, cluster resolution, and process trigger routes."""
from __future__ import annotations

import threading
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import settings
from app.database import get_db
from app.main import get_current_user, require_role
from app.models import ReviewDecision, ReviewItem

router = APIRouter(tags=["review"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/api/events/{event_id}/review", response_model=List[ReviewItem])
def get_review_queue(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    """Return untagged faces for the event that may need manual review."""
    event = db.execute("SELECT id FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Get faces without a confirmed person_id (person_id IS NULL), grouped by cluster
    rows = db.execute(
        """SELECT f.id, f.photo_id, f.cluster_id, f.thumbnail_path, f.quality_score
           FROM faces f
           JOIN photos p ON p.id=f.photo_id
           WHERE p.event_id=? AND f.person_id IS NULL
           ORDER BY f.cluster_id, f.quality_score DESC""",
        (event_id,),
    ).fetchall()

    items = []
    for row in rows:
        items.append(
            ReviewItem(
                face_id=row["id"],
                photo_id=row["photo_id"],
                cluster_id=row["cluster_id"],
                suggested_person_id=None,
                suggested_person_name=None,
                confidence=None,
                thumbnail_path=row["thumbnail_path"],
            )
        )
    return items


@router.post("/api/review/{face_id}/resolve")
def resolve_review(
    face_id: int,
    body: ReviewDecision,
    current_user: dict = Depends(require_role("admin", "editor")),
    db=Depends(_get_db),
):
    """Resolve a review item: assign to existing person or create new."""
    face = db.execute("SELECT * FROM faces WHERE id=?", (face_id,)).fetchone()
    if not face:
        raise HTTPException(status_code=404, detail="Face not found")

    if body.person_id is not None:
        # Merge into existing person
        person = db.execute("SELECT id FROM persons WHERE id=?", (body.person_id,)).fetchone()
        if not person:
            raise HTTPException(status_code=404, detail="Person not found")
        db.execute("UPDATE faces SET person_id=? WHERE id=?", (body.person_id, face_id))
        db.commit()
        return {"face_id": face_id, "person_id": body.person_id, "action": "merged"}

    elif body.create_new_person and body.new_person_name:
        # Create new person
        cur = db.execute(
            "INSERT INTO persons (name, category) VALUES (?,?)",
            (body.new_person_name, "attendee"),
        )
        db.commit()
        new_person_id = cur.lastrowid
        db.execute("UPDATE faces SET person_id=? WHERE id=?", (new_person_id, face_id))
        db.commit()
        return {"face_id": face_id, "person_id": new_person_id, "action": "created"}

    else:
        # Skip / mark as unknown
        return {"face_id": face_id, "person_id": None, "action": "skipped"}


@router.post("/api/events/{event_id}/process", status_code=status.HTTP_202_ACCEPTED)
def trigger_processing(
    event_id: int,
    current_user: dict = Depends(require_role("admin", "editor")),
    db=Depends(_get_db),
):
    """Trigger background processing for an event."""
    event = db.execute("SELECT id, status FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if event["status"] == "processing":
        raise HTTPException(status_code=409, detail="Event is already being processed")

    def run_pipeline():
        from app.pipeline.processor import process_event
        process_event(event_id, settings.DATABASE_PATH)

    thread = threading.Thread(target=run_pipeline, daemon=True)
    thread.start()

    return {"event_id": event_id, "status": "processing", "message": "Processing started"}
