import pytest
from app.pipeline.quality import compute_quality_score


def test_front_facing_scores_high():
    """Front-facing face with high confidence and good size should score > 80."""
    score = compute_quality_score(
        confidence=1.0,
        face_w=200, face_h=260,
        img_w=500, img_h=500,
        yaw=0.0, pitch=0.0, roll=0.0
    )
    assert score > 80, f"Expected > 80, got {score}"


def test_side_profile_scores_low():
    """Side profile face with large yaw, low confidence and tiny size should score < 50."""
    score = compute_quality_score(
        confidence=0.5,
        face_w=30, face_h=39,
        img_w=1000, img_h=1000,
        yaw=90.0, pitch=20.0, roll=15.0
    )
    assert score < 50, f"Expected < 50, got {score}"


def test_large_face_scores_higher_than_small():
    """A larger face (relative to image) should score higher than a tiny one."""
    large_score = compute_quality_score(
        confidence=0.9,
        face_w=300, face_h=390,
        img_w=500, img_h=500,
        yaw=5.0, pitch=5.0, roll=2.0
    )
    small_score = compute_quality_score(
        confidence=0.9,
        face_w=20, face_h=26,
        img_w=500, img_h=500,
        yaw=5.0, pitch=5.0, roll=2.0
    )
    assert large_score > small_score, f"large={large_score} should > small={small_score}"


def test_score_clamped_between_0_and_100():
    """Score must always be between 0 and 100 regardless of inputs."""
    # Worst case
    low = compute_quality_score(
        confidence=0.0,
        face_w=1, face_h=1,
        img_w=10000, img_h=10000,
        yaw=180.0, pitch=180.0, roll=180.0
    )
    # Best case
    high = compute_quality_score(
        confidence=1.0,
        face_w=1000, face_h=1000,
        img_w=100, img_h=100,
        yaw=0.0, pitch=0.0, roll=0.0
    )
    assert 0.0 <= low <= 100.0, f"low={low} out of range"
    assert 0.0 <= high <= 100.0, f"high={high} out of range"
