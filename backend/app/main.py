"""FastAPI application entry point."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import Callable, List

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.auth import decode_token
from app.config import settings
from app.database import init_db


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(settings.THUMBNAIL_DIR, exist_ok=True)
    init_db(settings.DATABASE_PATH)
    yield


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(title="FaceRoll API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Auth dependencies
# ---------------------------------------------------------------------------

def get_current_user(request: Request) -> dict:
    """Read JWT from cookie 'token' or Authorization header, return decoded payload."""
    token: str | None = request.cookies.get("token")
    if token is None:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[len("Bearer "):]

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    return payload


def require_role(*roles: str) -> Callable:
    """Return a FastAPI dependency that checks the current user's role."""

    def dependency(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role(s): {', '.join(roles)}",
            )
        return current_user

    return dependency


# ---------------------------------------------------------------------------
# Static file serving (Task 30)
# ---------------------------------------------------------------------------

@app.get("/uploads/{filename:path}")
def serve_upload(filename: str):
    """Serve uploaded photo files."""
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


@app.get("/thumbnails/{filepath:path}")
def serve_thumbnail(filepath: str):
    """Serve face thumbnail files."""
    file_path = os.path.join(settings.THUMBNAIL_DIR, filepath)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


# ---------------------------------------------------------------------------
# Register routers
# ---------------------------------------------------------------------------

from app.routes.auth_routes import router as auth_router
from app.routes.event_routes import router as event_router
from app.routes.photo_routes import router as photo_router
from app.routes.face_routes import router as face_router
from app.routes.person_routes import router as person_router
from app.routes.review_routes import router as review_router
from app.routes.export_routes import router as export_router
from app.routes.admin_routes import router as admin_router

app.include_router(auth_router, prefix="/api/auth")
app.include_router(event_router, prefix="/api/events")
app.include_router(photo_router)
app.include_router(face_router)
app.include_router(person_router)
app.include_router(review_router)
app.include_router(export_router)
app.include_router(admin_router, prefix="/api/admin")
