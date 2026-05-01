import pytest
import numpy as np
from app.pipeline.clustering import cluster_faces


def test_distinct_groups_cluster_separately():
    """Faces from two distinct groups should receive different cluster labels."""
    rng = np.random.default_rng(0)
    # Group A: embeddings near [1, 0, 0, 0]
    group_a = [rng.normal([1, 0, 0, 0], 0.01) for _ in range(5)]
    # Group B: embeddings near [0, 1, 0, 0]
    group_b = [rng.normal([0, 1, 0, 0], 0.01) for _ in range(5)]

    face_ids = list(range(10))
    embeddings = group_a + group_b

    result = cluster_faces(face_ids, embeddings, min_cluster_size=2)

    assert set(result.keys()) == set(range(10))
    labels_a = [result[i] for i in range(5)]
    labels_b = [result[i] for i in range(5, 10)]

    # Each group should share the same label internally
    assert len(set(labels_a)) == 1, f"Group A labels should match: {labels_a}"
    assert len(set(labels_b)) == 1, f"Group B labels should match: {labels_b}"
    # The two groups should have different labels
    assert labels_a[0] != labels_b[0], "Groups A and B should be in different clusters"


def test_single_face_returns_noise():
    """A single face should be labeled as noise (-1)."""
    result = cluster_faces([42], [[0.5, 0.5, 0.5]], min_cluster_size=2)
    assert result == {42: -1}


def test_empty_returns_empty_dict():
    """Empty inputs should return an empty dict."""
    result = cluster_faces([], [], min_cluster_size=2)
    assert result == {}
