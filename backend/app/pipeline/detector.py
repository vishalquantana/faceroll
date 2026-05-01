import numpy as np
import cv2
from insightface.app import FaceAnalysis
from app.config import settings

_app = None

def _get_app() -> FaceAnalysis:
    global _app
    if _app is None:
        _app = FaceAnalysis(name=settings.FACE_MODEL, providers=["CPUExecutionProvider"])
        _app.prepare(ctx_id=0, det_size=(640, 640))
    return _app

def detect_faces(image_path: str) -> list[dict]:
    try:
        img = cv2.imread(image_path)
        if img is None:
            return []
    except Exception:
        return []

    app = _get_app()
    faces = app.get(img)

    results = []
    for face in faces:
        x1, y1, x2, y2 = face.bbox.astype(int)
        w = x2 - x1
        h = y2 - y1
        pose = (0.0, 0.0, 0.0)
        if hasattr(face, "pose"):
            pose = tuple(float(v) for v in face.pose)

        results.append({
            "bbox": (int(x1), int(y1), int(w), int(h)),
            "embedding": face.embedding.astype(np.float32),
            "confidence": float(face.det_score),
            "pose": pose,
        })
    return results
