import pytest
import os
import tempfile
from PIL import Image


def _make_test_image(path, width=400, height=400, color=(200, 180, 160)):
    """Create a simple solid-color test image."""
    img = Image.new("RGB", (width, height), color=color)
    img.save(path, "JPEG")


def test_basic_crop_produces_150x150():
    """crop_face_thumbnail should produce a 150x150 JPEG file."""
    from app.pipeline.thumbnails import crop_face_thumbnail, THUMBNAIL_SIZE

    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "photo.jpg")
        _make_test_image(img_path, width=400, height=400)

        bbox = (100, 100, 150, 150)  # x, y, w, h — well within image
        out_path = crop_face_thumbnail(img_path, bbox, tmpdir, face_id=42)

        assert os.path.isfile(out_path), "Output file should exist"
        assert out_path.endswith("face_42.jpg")

        result_img = Image.open(out_path)
        assert result_img.size == (THUMBNAIL_SIZE, THUMBNAIL_SIZE), (
            f"Expected {THUMBNAIL_SIZE}x{THUMBNAIL_SIZE}, got {result_img.size}"
        )


def test_edge_bbox_clamps_without_error():
    """crop_face_thumbnail with a bbox near the image edge should not raise."""
    from app.pipeline.thumbnails import crop_face_thumbnail, THUMBNAIL_SIZE

    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "photo.jpg")
        _make_test_image(img_path, width=200, height=200)

        # bbox that extends beyond image boundaries
        bbox = (170, 170, 80, 80)  # would go to 250x250, beyond 200x200 image
        out_path = crop_face_thumbnail(img_path, bbox, tmpdir, face_id=1)

        assert os.path.isfile(out_path), "Output file should exist even for edge bbox"
        result_img = Image.open(out_path)
        assert result_img.size == (THUMBNAIL_SIZE, THUMBNAIL_SIZE)
