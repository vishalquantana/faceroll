import pytest
import os
import tempfile
import numpy as np


def _create_test_video(path, num_frames=10, fps=10, width=64, height=64):
    """Create a minimal test video using cv2.VideoWriter."""
    import cv2
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    writer = cv2.VideoWriter(path, fourcc, fps, (width, height))
    for i in range(num_frames):
        # Solid color frame, varying slightly per frame
        color = int((i / num_frames) * 200)
        frame = np.full((height, width, 3), color, dtype=np.uint8)
        writer.write(frame)
    writer.release()


def test_extract_frames_from_valid_video():
    """extract_frames should return a list of frame dicts from a valid video."""
    from app.pipeline.video import extract_frames

    with tempfile.TemporaryDirectory() as tmpdir:
        video_path = os.path.join(tmpdir, "test.avi")
        out_dir = os.path.join(tmpdir, "frames")

        _create_test_video(video_path, num_frames=10, fps=10)

        # Extract at 1 fps from a 10fps video → ~1 frame per second → expect ~1 frame
        frames = extract_frames(video_path, out_dir, fps=1)

        assert isinstance(frames, list), "Should return a list"
        assert len(frames) >= 1, "Should extract at least one frame"

        for f in frames:
            assert "path" in f
            assert "timestamp" in f
            assert "frame_index" in f
            assert os.path.isfile(f["path"]), f"Frame file should exist: {f['path']}"


def test_extract_frames_bad_path_returns_empty():
    """extract_frames with a nonexistent video path should return empty list."""
    from app.pipeline.video import extract_frames

    with tempfile.TemporaryDirectory() as tmpdir:
        result = extract_frames("/nonexistent/video.mp4", tmpdir, fps=1)
        assert result == []
