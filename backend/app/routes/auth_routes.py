"""Auth routes: login, register, logout."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.auth import authenticate_user, create_token, create_user
from app.config import settings
from app.database import get_db
from app.models import LoginRequest, LoginResponse, RegisterRequest, UserResponse

router = APIRouter(tags=["auth"])


def _get_db_conn():
    conn = get_db(settings.DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, response: Response):
    db = get_db(settings.DATABASE_PATH)
    try:
        user = authenticate_user(db, body.email, body.password)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )
        token = create_token(user["id"], user["email"], user["role"])
        response.set_cookie(
            key="token",
            value=token,
            httponly=True,
            samesite="lax",
            max_age=86400,
        )
        return LoginResponse(
            token=token,
            user=UserResponse(
                id=user["id"],
                email=user["email"],
                name=user["name"],
                role=user["role"],
                created_at=user["created_at"],
            ),
        )
    finally:
        db.close()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest):
    db = get_db(settings.DATABASE_PATH)
    try:
        try:
            user_id = create_user(db, body.email, body.password, body.name, body.role)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
        row = db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        return UserResponse(
            id=row["id"],
            email=row["email"],
            name=row["name"],
            role=row["role"],
            created_at=row["created_at"],
        )
    finally:
        db.close()


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("token")
    return {"message": "Logged out"}
