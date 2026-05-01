import pytest
import jwt

from app.auth import (
    hash_password,
    verify_password,
    create_token,
    decode_token,
    create_user,
    authenticate_user,
)
from app.config import settings


# ---------------------------------------------------------------------------
# 1. hash_password / verify_password
# ---------------------------------------------------------------------------

def test_hash_and_verify_password():
    pw = "supersecret"
    hashed = hash_password(pw)
    assert hashed != pw
    assert verify_password(pw, hashed)


def test_verify_password_wrong():
    hashed = hash_password("correct")
    assert not verify_password("wrong", hashed)


# ---------------------------------------------------------------------------
# 2. create_token / decode_token
# ---------------------------------------------------------------------------

def test_create_and_decode_token():
    token = create_token(user_id=42, email="alice@example.com", role="admin")
    payload = decode_token(token)
    assert payload["sub"] == "42"
    assert payload["email"] == "alice@example.com"
    assert payload["role"] == "admin"


def test_decode_invalid_token_raises():
    with pytest.raises(jwt.InvalidTokenError):
        decode_token("not.a.valid.token")


# ---------------------------------------------------------------------------
# 3. create_user
# ---------------------------------------------------------------------------

def test_create_user(db):
    uid = create_user(db, "bob@example.com", "password123", "Bob", "editor")
    assert isinstance(uid, int)
    assert uid > 0

    row = db.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    assert row["email"] == "bob@example.com"
    assert row["role"] == "editor"


def test_create_user_duplicate_email_raises(db):
    create_user(db, "dup@example.com", "pass1", "First", "viewer")
    with pytest.raises(ValueError, match="already registered"):
        create_user(db, "dup@example.com", "pass2", "Second", "viewer")


# ---------------------------------------------------------------------------
# 4. authenticate_user
# ---------------------------------------------------------------------------

def test_authenticate_user_success(db):
    create_user(db, "carol@example.com", "mypassword", "Carol", "viewer")
    row = authenticate_user(db, "carol@example.com", "mypassword")
    assert row is not None
    assert row["email"] == "carol@example.com"


def test_authenticate_user_wrong_password(db):
    create_user(db, "dan@example.com", "correctpass", "Dan", "viewer")
    result = authenticate_user(db, "dan@example.com", "wrongpass")
    assert result is None
