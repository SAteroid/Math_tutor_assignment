from typing import List, Dict, Any
from .vector_store import vector_store

SIM_THRESHOLD = 0.7  # tune this

def retrieve_from_kb(user_question: str, k: int = 3) -> List[Dict[str, Any]]:
    """
    Returns top-k results with score.
    Each item:
    {
      "score": float,
      "question": str,
      "steps": [...],
      "final_answer": str,
      "id": str
    }
    """
    search_results = vector_store.search(user_question, k=k)
    hits = []

    for idx, score in search_results:
        # out-of-range guard
        if idx < 0 or idx >= len(vector_store.records):
            continue
        rec = vector_store.records[idx]
        hits.append({
            "score": score,
            "id": rec["id"],
            "question": rec["question"],
            "steps": rec["steps"],
            "final_answer": rec["final_answer"]
        })
    return hits

def is_confident_match(hits: List[Dict[str, Any]]) -> bool:
    if not hits:
        return False
    best = hits[0]
    return best["score"] >= SIM_THRESHOLD
