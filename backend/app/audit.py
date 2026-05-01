from __future__ import annotations

import sqlite3
from typing import Any, Optional


def log_action(
    db: sqlite3.Connection,
    user_id: Optional[int],
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    old_value: Optional[Any] = None,
    new_value: Optional[Any] = None,
) -> int:
    """Insert an entry into audit_log and return the new row id.

    *old_value* and *new_value* are stored as strings (str(value) if not None).
    """
    old_str = str(old_value) if old_value is not None else None
    new_str = str(new_value) if new_value is not None else None

    cursor = db.execute(
        """
        INSERT INTO audit_log (user_id, action, entity_type, entity_id, old_value, new_value)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (user_id, action, entity_type, entity_id, old_str, new_str),
    )
    db.commit()
    return cursor.lastrowid
