import json
import os
import faiss
import numpy as np
from typing import List, Dict, Any, Tuple
from .embedder import get_embeddings

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "kb_seed.json")
DATA_PATH = os.path.abspath(DATA_PATH)

class VectorStore:
    def __init__(self):
        self.records = []
        self.index = None
        self.dim = None

    def load_kb(self):
        with open(DATA_PATH, "r") as f:
            self.records = json.load(f)

        questions = [rec["question"] for rec in self.records]
        all_embs = get_embeddings(questions)  # shape [N, D]

        self.dim = all_embs.shape[1]
        # Build FAISS index
        self.index = faiss.IndexFlatIP(self.dim)  # inner product
        # Normalize for cosine sim
        norms = np.linalg.norm(all_embs, axis=1, keepdims=True) + 1e-9
        normalized = all_embs / norms
        self.index.add(normalized)

    def search(self, query: str, k: int = 3) -> List[Tuple[int, float]]:
        """
        Returns list of (record_idx, score)
        score is cosine similarity
        """
        q_emb = get_embeddings([query])  # shape [1, dim]
        q_norm = np.linalg.norm(q_emb, axis=1, keepdims=True) + 1e-9
        q_emb_norm = q_emb / q_norm

        sims, idxs = self.index.search(q_emb_norm, k)
        sims_list = sims[0].tolist()
        idxs_list = idxs[0].tolist()

        return list(zip(idxs_list, sims_list))
    def reload_kb(self):
        """Reload KB from disk and rebuild FAISS index."""
        self.records = []
        self.index = None
        self.dim = None
        self.load_kb()


# create global instance
vector_store = VectorStore()
vector_store.load_kb()
def reload_kb(self):
    self.records = []
    self.index = None
    self.dim = None
    self.load_kb()

