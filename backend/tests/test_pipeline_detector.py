import pytest
import numpy as np
import os
import tempfile


def test_detect_faces_returns_list():
    """detect_faces should always return a list."""
    try:
        from app.pipeline.detector import detect_faces
    except ImportError as e:
        pytest.skip(f"InsightFace not available: {e}")

    # Create a blank image (no real faces — will return empty list)
    import cv2
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        tmp_path = f.name
    try:
        blank = np.zeros((100, 100, 3), dtype=np.uint8)
        cv2.imwrite(tmp_path, blank)
        result = detect_faces(tmp_path)
        assert isinstance(result, list)
    finally:
        os.unlink(tmp_path)


def test_detect_faces_bad_path_returns_empty():
    """detect_faces on a nonexistent path should return empty list."""
    try:
        from app.pipeline.detector import detect_faces
    except ImportError as e:
        pytest.skip(f"InsightFace not available: {e}")

    result = detect_faces("/nonexistent/path/image.jpg")
    assert result == []


def test_detect_faces_result_structure():
    """Each detected face dict should have expected keys."""
    try:
        from app.pipeline.detector import detect_faces
    except ImportError as e:
        pytest.skip(f"InsightFace not available: {e}")

    import cv2
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f:
        tmp_path = f.name
    try:
        blank = np.zeros((200, 200, 3), dtype=np.uint8)
        cv2.imwrite(tmp_path, blank)
        result = detect_faces(tmp_path)
        assert isinstance(result, list)
        for face in result:
            assert "bbox" in face
            assert "embedding" in face
            assert "confidence" in face
            assert "pose" in face
            assert len(face["bbox"]) == 4
            assert isinstance(face["embedding"], np.ndarray)
    finally:
        os.unlink(tmp_path)
