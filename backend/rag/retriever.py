import os
import faiss
import numpy as np
from .config import INDEX_FILE, META_FILE
from .embeddings import embed_query

def load_index_and_meta():
    if not os.path.exists(INDEX_FILE) or not os.path.exists(META_FILE):
        return None, None
    index = faiss.read_index(str(INDEX_FILE))
    meta = np.load(META_FILE, allow_pickle=True)
    return index, meta

def retrieve_top_k(query: str, k: int = 5):
    index, meta = load_index_and_meta()
    if index is None:
        return []

    q_vec = embed_query(query)
    D, I = index.search(np.array([q_vec]), k)
    results = []
    for score, idx in zip(D[0], I[0]):
        if idx == -1:
            continue
        results.append({
    "meta": meta[idx],   # ← dict directly
    "score": float(score),
    "index": int(idx)
})

    return results
