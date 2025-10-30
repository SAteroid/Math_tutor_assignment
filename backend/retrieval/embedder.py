from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List

# Load once globally so it's cached
# You can choose a small model like "all-MiniLM-L6-v2"
_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
_embedder_model = SentenceTransformer(_MODEL_NAME)

def get_embedding(text: str) -> np.ndarray:
    """
    Returns a 1D numpy array embedding for a single string.
    """
    emb = _embedder_model.encode([text], convert_to_numpy=True)[0]
    return emb.astype("float32")

def get_embeddings(texts: List[str]) -> np.ndarray:
    """
    Returns a 2D numpy array [len(texts), dim] for a list of strings.
    """
    embs = _embedder_model.encode(texts, convert_to_numpy=True)
    return embs.astype("float32")
