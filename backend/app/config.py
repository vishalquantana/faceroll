import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "./faceroll.db")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "dev-secret-change-me")
    S3_BUCKET: str = os.getenv("S3_BUCKET", "")
    S3_ACCESS_KEY: str = os.getenv("S3_ACCESS_KEY", "")
    S3_SECRET_KEY: str = os.getenv("S3_SECRET_KEY", "")
    S3_REGION: str = os.getenv("S3_REGION", "us-east-1")
    FACE_MODEL: str = os.getenv("FACE_MODEL", "buffalo_l")
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.6"))
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    THUMBNAIL_DIR: str = os.getenv("THUMBNAIL_DIR", "./thumbnails")

settings = Settings()
