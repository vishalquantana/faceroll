import sqlite3
import pytest
from app.database import init_db, get_db


EXPECTED_TABLES = {
    "users",
    "events",
    "photos",
    "persons",
    "faces",
    "person_events",
    "audit_log",
}


def test_init_db_creates_all_tables(db_path):
    """init_db creates all 7 required tables."""
    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )
    tables = {row[0] for row in cursor.fetchall()}
    conn.close()
    assert EXPECTED_TABLES.issubset(tables), f"Missing tables: {EXPECTED_TABLES - tables}"


def test_init_db_is_idempotent(db_path):
    """Calling init_db a second time does not raise an error."""
    init_db(db_path)  # second call — should not fail due to IF NOT EXISTS
    conn = sqlite3.connect(db_path)
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )
    tables = {row[0] for row in cursor.fetchall()}
    conn.close()
    assert EXPECTED_TABLES.issubset(tables)


def test_get_db_returns_working_connection(db_path):
    """get_db returns a connection with row_factory and usable queries."""
    conn = get_db(db_path)
    try:
        row = conn.execute("SELECT 1 AS val").fetchone()
        assert row["val"] == 1, "row_factory (sqlite3.Row) should allow column name access"
    finally:
        conn.close()


def test_get_db_foreign_keys_enabled(db_path):
    """Foreign key enforcement is ON for connections from get_db."""
    conn = get_db(db_path)
    try:
        row = conn.execute("PRAGMA foreign_keys").fetchone()
        assert row[0] == 1
    finally:
        conn.close()


def test_get_db_wal_mode(db_path):
    """WAL journal mode is enabled for connections from get_db."""
    conn = get_db(db_path)
    try:
        row = conn.execute("PRAGMA journal_mode").fetchone()
        assert row[0] == "wal"
    finally:
        conn.close()
