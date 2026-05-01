from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt

from app.config import settings


# ---------------------------------------------------------------------------
# Password helpers
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Return a bcrypt hash of *password*."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Return True if *password* matches *password_hash*."""
    return bcrypt.checkpw(password.encode(), password_hash.encode())


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------

_ALGORITHM = "HS256"
_TOKEN_EXPIRE_HOURS = 24


def create_token(user_id: int, email: str, role: str) -> str:
    """Return a signed JWT for the given user."""
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "exp": datetime.now(tz=timezone.utc) + timedelta(hours=_TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=_ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and verify a JWT.  Raises jwt.InvalidTokenError on failure."""
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[_ALGORITHM])


# ---------------------------------------------------------------------------
# User management
# ---------------------------------------------------------------------------

def create_user(
    db: sqlite3.Connection,
    email: str,
    password: str,
    name: str,
    role: str = "viewer",
) -> int:
    """Insert a new user and return the new row id.

    Raises ValueError on duplicate e-mail.
    """
    password_hash = hash_password(password)
    try:
        cursor = db.execute(
            "INSERT INTO users (email, password_hash, name, role) VALUES (?, ?, ?, ?)",
            (email, password_hash, name, role),
        )
        db.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as exc:
        raise ValueError(f"Email already registered: {email}") from exc


def authenticate_user(
    db: sqlite3.Connection,
    email: str,
    password: str,
) -> Optional[sqlite3.Row]:
    """Return the user row if credentials are valid, else None."""
    row = db.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    if row is None:
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    return row
