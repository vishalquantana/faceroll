import sqlite3


def init_db(db_path: str) -> None:
    """Initialize the database with all tables and indexes."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'viewer' CHECK(role IN ('admin', 'editor', 'viewer')),
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT,
            location TEXT,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'uploading' CHECK(status IN ('uploading', 'processing', 'ready')),
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
            s3_key TEXT,
            local_path TEXT,
            filename TEXT NOT NULL,
            exif_timestamp TEXT,
            upload_timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            uploaded_by INTEGER REFERENCES users(id),
            width INTEGER,
            height INTEGER,
            source_type TEXT NOT NULL DEFAULT 'photo' CHECK(source_type IN ('photo', 'video_frame')),
            source_video_id INTEGER REFERENCES photos(id)
        );

        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'attendee' CHECK(category IN ('attendee', 'staff', 'speaker', 'vip', 'ignore')),
            organization TEXT,
            email TEXT,
            phone TEXT,
            social_links TEXT DEFAULT '{}',
            notes TEXT,
            custom_fields TEXT DEFAULT '{}',
            profile_face_id INTEGER,
            representative_embedding BLOB,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS faces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            photo_id INTEGER NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
            person_id INTEGER REFERENCES persons(id) ON DELETE SET NULL,
            bbox_x REAL,
            bbox_y REAL,
            bbox_w REAL,
            bbox_h REAL,
            embedding BLOB,
            thumbnail_path TEXT,
            detection_confidence REAL,
            quality_score REAL,
            pose_yaw REAL,
            pose_pitch REAL,
            pose_roll REAL,
            cluster_id INTEGER
        );

        CREATE TABLE IF NOT EXISTS person_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
            event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
            first_seen_at TEXT,
            last_seen_at TEXT,
            photo_count INTEGER NOT NULL DEFAULT 0,
            UNIQUE(person_id, event_id)
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER REFERENCES users(id),
            action TEXT NOT NULL,
            entity_type TEXT,
            entity_id INTEGER,
            old_value TEXT,
            new_value TEXT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE INDEX IF NOT EXISTS idx_photos_event_id ON photos(event_id);
        CREATE INDEX IF NOT EXISTS idx_photos_uploaded_by ON photos(uploaded_by);
        CREATE INDEX IF NOT EXISTS idx_faces_photo_id ON faces(photo_id);
        CREATE INDEX IF NOT EXISTS idx_faces_person_id ON faces(person_id);
        CREATE INDEX IF NOT EXISTS idx_faces_cluster_id ON faces(cluster_id);
        CREATE INDEX IF NOT EXISTS idx_person_events_person_id ON person_events(person_id);
        CREATE INDEX IF NOT EXISTS idx_person_events_event_id ON person_events(event_id);
        CREATE INDEX IF NOT EXISTS idx_audit_log_user_id ON audit_log(user_id);
        CREATE INDEX IF NOT EXISTS idx_audit_log_entity ON audit_log(entity_type, entity_id);
    """)

    conn.commit()
    conn.close()


def get_db(db_path: str) -> sqlite3.Connection:
    """Return a database connection with row_factory set."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn
