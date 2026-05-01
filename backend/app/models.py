from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    email: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user: "UserResponse"


class RegisterRequest(BaseModel):
    email: str
    password: str
    name: str
    role: str = "viewer"


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    role: str
    created_at: str


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------

class EventCreate(BaseModel):
    name: str
    date: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None


class EventUpdate(BaseModel):
    name: Optional[str] = None
    date: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    name: str
    date: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: str
    created_at: str
    updated_at: str


# ---------------------------------------------------------------------------
# Photos
# ---------------------------------------------------------------------------

class PhotoResponse(BaseModel):
    id: int
    event_id: int
    s3_key: Optional[str] = None
    local_path: Optional[str] = None
    filename: str
    exif_timestamp: Optional[str] = None
    upload_timestamp: str
    uploaded_by: Optional[int] = None
    width: Optional[int] = None
    height: Optional[int] = None
    source_type: str
    source_video_id: Optional[int] = None


# ---------------------------------------------------------------------------
# Faces
# ---------------------------------------------------------------------------

class FaceResponse(BaseModel):
    id: int
    photo_id: int
    person_id: Optional[int] = None
    bbox_x: Optional[float] = None
    bbox_y: Optional[float] = None
    bbox_w: Optional[float] = None
    bbox_h: Optional[float] = None
    thumbnail_path: Optional[str] = None
    detection_confidence: Optional[float] = None
    quality_score: Optional[float] = None
    pose_yaw: Optional[float] = None
    pose_pitch: Optional[float] = None
    pose_roll: Optional[float] = None
    cluster_id: Optional[int] = None


class TagFaceRequest(BaseModel):
    person_id: int


# ---------------------------------------------------------------------------
# Persons
# ---------------------------------------------------------------------------

class PersonCreate(BaseModel):
    name: str
    category: str = "attendee"
    organization: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    social_links: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None


class PersonUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    organization: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    social_links: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    profile_face_id: Optional[int] = None


class PersonResponse(BaseModel):
    id: int
    name: str
    category: str
    organization: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    social_links: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None
    profile_face_id: Optional[int] = None
    created_at: str
    updated_at: str


class PersonEventSummary(BaseModel):
    event_id: int
    event_name: str
    first_seen_at: Optional[str] = None
    last_seen_at: Optional[str] = None
    photo_count: int


class PersonDetailResponse(BaseModel):
    person: PersonResponse
    events: List[PersonEventSummary]
    face_count: int


# ---------------------------------------------------------------------------
# Review queue
# ---------------------------------------------------------------------------

class ReviewItem(BaseModel):
    face_id: int
    photo_id: int
    cluster_id: Optional[int] = None
    suggested_person_id: Optional[int] = None
    suggested_person_name: Optional[str] = None
    confidence: Optional[float] = None
    thumbnail_path: Optional[str] = None


class ReviewDecision(BaseModel):
    face_id: int
    person_id: Optional[int] = None  # None means "unknown / skip"
    create_new_person: bool = False
    new_person_name: Optional[str] = None


# ---------------------------------------------------------------------------
# Audit log
# ---------------------------------------------------------------------------

class AuditLogEntry(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    timestamp: str


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

class ExportRequest(BaseModel):
    event_id: int
    format: str = "pdf"  # "pdf" or "csv"
    include_photos: bool = True
    include_persons: bool = True
