import numpy as np
from hdbscan import HDBSCAN

def cluster_faces(face_ids, embeddings, min_cluster_size=2) -> dict[int, int]:
    if len(face_ids) == 0: return {}
    if len(face_ids) == 1: return {face_ids[0]: -1}
    matrix = np.array(embeddings)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1
    matrix = matrix / norms
    clusterer = HDBSCAN(min_cluster_size=min_cluster_size, metric="euclidean", min_samples=1)
    labels = clusterer.fit_predict(matrix)
    return {fid: int(label) for fid, label in zip(face_ids, labels)}
