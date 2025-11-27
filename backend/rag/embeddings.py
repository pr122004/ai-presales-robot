import numpy as np
import google.generativeai as genai
from .config import GEMINI_API_KEY, EMBEDDING_MODEL_NAME

genai.configure(api_key=GEMINI_API_KEY)

def embed_texts(texts):
    """
    texts: list of strings
    returns: numpy array (N, D)
    """
    vectors = []
    for t in texts:
        resp = genai.embed_content(
            model=EMBEDDING_MODEL_NAME,
            content=t
        )
        vectors.append(resp["embedding"])
    return np.array(vectors, dtype="float32")


def embed_query(query: str):
    resp = genai.embed_content(
        model=EMBEDDING_MODEL_NAME,
        content=query
    )
    return np.array(resp["embedding"], dtype="float32")
