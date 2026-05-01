"""Event CRUD routes."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status

from app.audit import log_action
from app.config import settings
from app.database import get_db
from app.main import get_current_user, require_role
from app.models import EventCreate, EventResponse, EventUpdate

router = APIRouter(tags=["events"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


def _row_to_event(row) -> EventResponse:
    return EventResponse(
        id=row["id"],
        name=row["name"],
        date=row["date"],
        location=row["location"],
        description=row["description"],
        status=row["status"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    body: EventCreate,
    current_user: dict = Depends(require_role("admin", "editor")),
    db=Depends(_get_db),
):
    cur = db.execute(
        """INSERT INTO events (name, date, location, description)
           VALUES (?,?,?,?)""",
        (body.name, body.date, body.location, body.description),
    )
    db.commit()
    event_id = cur.lastrowid
    log_action(db, int(current_user["sub"]), "create", "event", event_id, new_value=body.name)
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    return _row_to_event(row)


@router.get("", response_model=List[dict])
def list_events(
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    rows = db.execute("SELECT * FROM events ORDER BY created_at DESC").fetchall()
    result = []
    for row in rows:
        photo_count = db.execute(
            "SELECT COUNT(*) AS cnt FROM photos WHERE event_id=?", (row["id"],)
        ).fetchone()["cnt"]
        people_count = db.execute(
            "SELECT COUNT(DISTINCT person_id) AS cnt FROM person_events WHERE event_id=?",
            (row["id"],),
        ).fetchone()["cnt"]
        event_dict = dict(row)
        event_dict["photo_count"] = photo_count
        event_dict["people_count"] = people_count
        result.append(event_dict)
    return result


@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")
    return _row_to_event(row)


@router.patch("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    body: EventUpdate,
    current_user: dict = Depends(require_role("admin", "editor")),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")

    updates = body.model_dump(exclude_none=True)
    if not updates:
        return _row_to_event(row)

    set_clause = ", ".join(f"{k}=?" for k in updates)
    values = list(updates.values()) + [event_id]
    db.execute(
        f"UPDATE events SET {set_clause}, updated_at=datetime('now') WHERE id=?",
        values,
    )
    db.commit()
    log_action(db, int(current_user["sub"]), "update", "event", event_id, new_value=str(updates))
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    return _row_to_event(row)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    current_user: dict = Depends(require_role("admin")),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Event not found")
    db.execute("DELETE FROM events WHERE id=?", (event_id,))
    db.commit()
    log_action(db, int(current_user["sub"]), "delete", "event", event_id)
