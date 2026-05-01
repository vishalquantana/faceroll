"""Admin routes: user management and audit log."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.audit import log_action
from app.auth import create_user
from app.config import settings
from app.database import get_db
from app.main import require_role
from app.models import AuditLogEntry, RegisterRequest, UserResponse

router = APIRouter(tags=["admin"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/users", response_model=List[UserResponse])
def list_users(
    current_user: dict = Depends(require_role("admin")),
    db=Depends(_get_db),
):
    rows = db.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    return [
        UserResponse(
            id=r["id"],
            email=r["email"],
            name=r["name"],
            role=r["role"],
            created_at=r["created_at"],
        )
        for r in rows
    ]


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_admin(
    body: RegisterRequest,
    current_user: dict = Depends(require_role("admin")),
    db=Depends(_get_db),
):
    try:
        user_id = create_user(db, body.email, body.password, body.name, body.role)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

    log_action(
        db,
        int(current_user["sub"]),
        "create_user",
        "user",
        user_id,
        new_value=f"{body.email} ({body.role})",
    )
    row = db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return UserResponse(
        id=row["id"],
        email=row["email"],
        name=row["name"],
        role=row["role"],
        created_at=row["created_at"],
    )


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    current_user: dict = Depends(require_role("admin")),
    db=Depends(_get_db),
):
    if int(current_user["sub"]) == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    row = db.execute("SELECT id FROM users WHERE id=?", (user_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")

    db.execute("DELETE FROM users WHERE id=?", (user_id,))
    db.commit()
    log_action(db, int(current_user["sub"]), "delete_user", "user", user_id)


@router.get("/audit", response_model=List[AuditLogEntry])
def get_audit_log(
    action: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: dict = Depends(require_role("admin")),
    db=Depends(_get_db),
):
    query = "SELECT * FROM audit_log WHERE 1=1"
    params: list = []

    if action:
        query += " AND action=?"
        params.append(action)
    if user_id is not None:
        query += " AND user_id=?"
        params.append(user_id)

    query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    rows = db.execute(query, params).fetchall()
    return [
        AuditLogEntry(
            id=r["id"],
            user_id=r["user_id"],
            action=r["action"],
            entity_type=r["entity_type"],
            entity_id=r["entity_id"],
            old_value=r["old_value"],
            new_value=r["new_value"],
            timestamp=r["timestamp"],
        )
        for r in rows
    ]
