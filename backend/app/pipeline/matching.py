import numpy as np

def cosine_similarity(a, b) -> float:
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0: return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))

def find_matching_person(target_embedding, candidates, high_threshold=0.7, low_threshold=0.5) -> dict:
    if not candidates: return {"person_id": None, "status": "new", "similarity": 0.0}
    best_sim = -1.0
    best_person_id = None
    for c in candidates:
        sim = cosine_similarity(target_embedding, c["embedding"])
        if sim > best_sim:
            best_sim = sim
            best_person_id = c["person_id"]
    if best_sim >= high_threshold: return {"person_id": best_person_id, "status": "auto", "similarity": best_sim}
    elif best_sim >= low_threshold: return {"person_id": best_person_id, "status": "review", "similarity": best_sim}
    else: return {"person_id": None, "status": "new", "similarity": best_sim}
