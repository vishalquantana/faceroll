"""Photo upload and listing routes."""
from __future__ import annotations

import os
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.config import settings
from app.database import get_db
from app.main import get_current_user
from app.models import PhotoResponse
from app import s3

router = APIRouter(tags=["photos"])


def _get_db():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


def _row_to_photo(row) -> PhotoResponse:
    return PhotoResponse(
        id=row["id"],
        event_id=row["event_id"],
        s3_key=row["s3_key"],
        local_path=row["local_path"],
        filename=row["filename"],
        exif_timestamp=row["exif_timestamp"],
        upload_timestamp=row["upload_timestamp"],
        uploaded_by=row["uploaded_by"],
        width=row["width"],
        height=row["height"],
        source_type=row["source_type"],
        source_video_id=row["source_video_id"],
    )


def _extract_exif_timestamp(file_path: str) -> Optional[str]:
    """Extract datetime from EXIF data if available."""
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS

        img = Image.open(file_path)
        exif_data = img._getexif()
        if exif_data:
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag == "DateTimeOriginal":
                    return str(value)
    except Exception:
        pass
    return None


def _detect_source_type(filename: str) -> str:
    """Return 'video_frame' for video files, 'photo' otherwise."""
    ext = os.path.splitext(filename)[1].lower()
    video_exts = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}
    return "video_frame" if ext in video_exts else "photo"


@router.post("/api/events/{event_id}/photos", response_model=PhotoResponse, status_code=status.HTTP_201_CREATED)
def upload_photo(
    event_id: int,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    # Verify event exists
    event = db.execute("SELECT id FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Save to local uploads dir
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    filename = file.filename or "upload"
    local_path = os.path.join(settings.UPLOAD_DIR, f"{event_id}_{filename}")

    with open(local_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    exif_timestamp = _extract_exif_timestamp(local_path)
    source_type = _detect_source_type(filename)

    # Upload to S3 if configured
    s3_key = None
    if settings.S3_BUCKET:
        s3_key = f"events/{event_id}/{filename}"
        s3.upload_file(local_path, s3_key, content_type=file.content_type)

    cur = db.execute(
        """INSERT INTO photos (event_id, s3_key, local_path, filename, exif_timestamp,
           uploaded_by, source_type)
           VALUES (?,?,?,?,?,?,?)""",
        (
            event_id,
            s3_key,
            local_path,
            filename,
            exif_timestamp,
            int(current_user["sub"]),
            source_type,
        ),
    )
    db.commit()
    photo_id = cur.lastrowid

    row = db.execute("SELECT * FROM photos WHERE id=?", (photo_id,)).fetchone()
    return _row_to_photo(row)


@router.get("/api/events/{event_id}/photos", response_model=List[PhotoResponse])
def list_photos(
    event_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    event = db.execute("SELECT id FROM events WHERE id=?", (event_id,)).fetchone()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    rows = db.execute(
        "SELECT * FROM photos WHERE event_id=? ORDER BY upload_timestamp DESC",
        (event_id,),
    ).fetchall()
    return [_row_to_photo(r) for r in rows]


@router.get("/api/photos/{photo_id}", response_model=PhotoResponse)
def get_photo(
    photo_id: int,
    current_user: dict = Depends(get_current_user),
    db=Depends(_get_db),
):
    row = db.execute("SELECT * FROM photos WHERE id=?", (photo_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Photo not found")
    return _row_to_photo(row)
