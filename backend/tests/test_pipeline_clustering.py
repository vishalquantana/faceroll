import pytest
import numpy as np
from app.pipeline.clustering import cluster_faces


def test_identical_embeddings_cluster_together():
    """Faces with identical embeddings should share the same cluster label (>= 0)."""
    embedding = [1.0, 0.0, 0.0, 0.0]
    face_ids = [1, 2, 3, 4]
    embeddings = [embedding] * 4

    result = cluster_faces(face_ids, embeddings, min_cluster_size=2)

    assert set(result.keys()) == {1, 2, 3, 4}
    labels = list(result.values())
    # All should be in the same cluster (same label, not -1 noise)
    assert len(set(labels)) == 1, f"Expected 1 cluster, got labels: {labels}"
    assert labels[0] >= 0, f"Expected cluster label >= 0, got {labels[0]}"


def test_single_face_returns_noise():
    """A single face should be labeled as noise (-1)."""
    result = cluster_faces([42], [[0.5, 0.5, 0.5]], min_cluster_size=2)
    assert result == {42: -1}


def test_empty_returns_empty_dict():
    """Empty inputs should return an empty dict."""
    result = cluster_faces([], [], min_cluster_size=2)
    assert result == {}
