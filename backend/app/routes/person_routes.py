"""Person CRUD routes."""
from __future__ import annotations

import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.config import settings
from app.database import get_db
from app.main import get_current_user, require_role
from app.models import (
    PersonDetailResponse,
    PersonEventSummary,
    PersonResponse,
    PersonUpdate,
)

router = APIRouter(tags=["persons"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


def _row_to_person(row) -> PersonResponse:
    def _parse_json(val, default):
        if val is None:
            return default
        if isinstance(val, (dict, list)):
            return val
        try:
            return json.loads(val)
        except Exception:
            return default

    return PersonResponse(
        id=row["id"],
        name=row["name"],
        category=row["category"],
        organization=row["organization"],
        email=row["email"],
        phone=row["phone"],
        social_links=_parse_json(row["social_links"], {}),
        notes=row["notes"],
        custom_fields=_parse_json(row["custom_fields"], {}),
        profile_face_id=row["profile_face_id"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.get("/api/events/{event_id}/people", response_model=List[PersonResponse])
def list_people_for_event(
    event_id: int,
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    event = db.execute("SELECT id FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    query = """
        SELECT DISTINCT p.* FROM persons p
        JOIN person_events pe ON pe.person_id=p.id
        WHERE pe.event_id=?
    """
    params: list = [event_id]

    if category:
        query += " AND p.category=?"
        params.append(category)

    if q:
        query += " AND (p.name LIKE ? OR p.organization LIKE ? OR p.email LIKE ?)"
        like = f"%{q}%"
        params.extend([like, like, like])

    query += " ORDER BY p.name"
    rows = db.execute(query, params).fetchall()
    return [_row_to_person(r) for r in rows]


@router.get("/api/people/search", response_model=List[PersonResponse])
def search_people(
    q: str = Query(..., min_length=1),
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    like = f"%{q}%"
    rows = db.execute(
        """SELECT * FROM persons
           WHERE name LIKE ? OR organization LIKE ? OR email LIKE ?
           ORDER BY name LIMIT 50""",
        (like, like, like),
    ).fetchall()
    return [_row_to_person(r) for r in rows]


@router.get("/api/people/{person_id}", response_model=PersonDetailResponse)
def get_person(
    person_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM persons WHERE id=?", (person_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Person not found")

    # Events this person appears in
    event_rows = db.execute(
        """SELECT pe.*, e.name as event_name FROM person_events pe
           JOIN events e ON e.id=pe.event_id
           WHERE pe.person_id=?""",
        (person_id,),
    ).fetchall()

    events = [
        PersonEventSummary(
            event_id=er["event_id"],
            event_name=er["event_name"],
            first_seen_at=er["first_seen_at"],
            last_seen_at=er["last_seen_at"],
            photo_count=er["photo_count"],
        )
        for er in event_rows
    ]

    face_count = db.execute(
        "SELECT COUNT(*) AS cnt FROM faces WHERE person_id=?", (person_id,)
    ).fetchone()["cnt"]

    return PersonDetailResponse(
        person=_row_to_person(row),
        events=events,
        face_count=face_count,
    )


@router.patch("/api/people/{person_id}", response_model=PersonResponse)
def update_person(
    person_id: int,
    body: PersonUpdate,
    current_user: dict = Depends(require_role("admin", "editor")),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM persons WHERE id=?", (person_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Person not found")

    updates = body.model_dump(exclude_none=True)
    if not updates:
        return _row_to_person(row)

    # Serialize dict fields
    for key in ("social_links", "custom_fields"):
        if key in updates and isinstance(updates[key], dict):
            updates[key] = json.dumps(updates[key])

    set_clause = ", ".join(f"{k}=?" for k in updates)
    values = list(updates.values()) + [person_id]
    db.execute(
        f"UPDATE persons SET {set_clause}, updated_at=datetime('now') WHERE id=?",
        values,
    )
    db.commit()
    row = db.execute("SELECT * FROM persons WHERE id=?", (person_id,)).fetchone()
    return _row_to_person(row)
