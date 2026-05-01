import pytest
import numpy as np
from app.pipeline.matching import cosine_similarity, find_matching_person


def test_identical_vectors_similarity_is_one():
    """Cosine similarity of identical vectors should be 1.0."""
    v = [1.0, 2.0, 3.0]
    assert abs(cosine_similarity(v, v) - 1.0) < 1e-6


def test_orthogonal_vectors_similarity_is_zero():
    """Cosine similarity of orthogonal vectors should be 0.0."""
    a = [1.0, 0.0, 0.0]
    b = [0.0, 1.0, 0.0]
    assert abs(cosine_similarity(a, b) - 0.0) < 1e-6


def test_exact_match_returns_auto():
    """A target embedding identical to a candidate should return status='auto'."""
    embedding = np.array([1.0, 0.0, 0.0])
    candidates = [{"person_id": 7, "embedding": np.array([1.0, 0.0, 0.0])}]
    result = find_matching_person(embedding, candidates)
    assert result["status"] == "auto"
    assert result["person_id"] == 7
    assert abs(result["similarity"] - 1.0) < 1e-6


def test_no_match_returns_new():
    """An orthogonal embedding should return status='new'."""
    target = np.array([1.0, 0.0, 0.0])
    candidates = [{"person_id": 3, "embedding": np.array([0.0, 1.0, 0.0])}]
    result = find_matching_person(target, candidates)
    assert result["status"] == "new"
    assert result["person_id"] is None


def test_empty_candidates_returns_new():
    """No candidates should return status='new' with person_id=None."""
    result = find_matching_person([1.0, 0.0], [])
    assert result == {"person_id": None, "status": "new", "similarity": 0.0}
