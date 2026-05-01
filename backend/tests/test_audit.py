from app.audit import log_action
from app.auth import create_user


def test_basic_log(db):
    """log_action inserts a row and returns a positive id."""
    uid = create_user(db, "auditor@example.com", "pass", "Auditor", "admin")
    row_id = log_action(db, user_id=uid, action="create", entity_type="event", entity_id=10)
    assert isinstance(row_id, int)
    assert row_id > 0

    row = db.execute("SELECT * FROM audit_log WHERE id = ?", (row_id,)).fetchone()
    assert row["user_id"] == uid
    assert row["action"] == "create"
    assert row["entity_type"] == "event"
    assert row["entity_id"] == 10
    assert row["old_value"] is None
    assert row["new_value"] is None


def test_log_with_old_and_new_value(db):
    """log_action stores old_value and new_value as strings."""
    uid1 = create_user(db, "editor1@example.com", "pass", "Editor1", "editor")
    uid2 = create_user(db, "editor2@example.com", "pass", "Editor2", "editor")
    row_id = log_action(
        db,
        user_id=uid2,
        action="update",
        entity_type="person",
        entity_id=5,
        old_value={"name": "Alice"},
        new_value={"name": "Alice Smith"},
    )

    row = db.execute("SELECT * FROM audit_log WHERE id = ?", (row_id,)).fetchone()
    assert row["action"] == "update"
    assert "Alice" in row["old_value"]
    assert "Alice Smith" in row["new_value"]
