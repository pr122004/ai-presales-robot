import os
import json
import fitz  # PyMuPDF
import numpy as np
import faiss

from pathlib import Path
from .embedder import embed_texts
from .config import (
    PDF_DIR,
    INDEX_DIR,
    META_FILE,
    INDEX_FILE,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)

# NEW: Load/Save chunk store file
CHUNK_STORE_FILE = Path(INDEX_FILE).with_suffix(".chunks.txt")

def save_chunk_store(chunks):
    with open(CHUNK_STORE_FILE, "w", encoding="utf-8") as f:
        for c in chunks:
            c = c.replace("\n", " ")
            f.write(c + "\n")
    print(f"Chunk store saved: {CHUNK_STORE_FILE}")


# ----------------------------------------------------------
# PDF → TEXT
# ----------------------------------------------------------
def extract_text_from_pdf(pdf_path: Path) -> str:
    print(f"Extracting: {pdf_path.name}")
    doc = fitz.open(str(pdf_path))
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    return full_text


# ----------------------------------------------------------
# TEXT → CHUNKS
# ----------------------------------------------------------
def chunk_text(text: str):
    chunks = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + CHUNK_SIZE, n)
        chunk = text[start:end].strip()
        if len(chunk) > 20:
            chunks.append(chunk)
        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


# ----------------------------------------------------------
# BUILD INDEX
# ----------------------------------------------------------
def rebuild_index():
    print("\n===== STARTING RAG INDEX BUILD =====")

    pdf_paths = list(Path(PDF_DIR).glob("*.pdf"))
    if not pdf_paths:
        print("❌ No PDFs found in data/pdfs/")
        return

    all_chunks = []
    all_metadata = []

    for pdf in pdf_paths:
        text = extract_text_from_pdf(pdf)
        chunks = chunk_text(text)

        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_metadata.append({"pdf": pdf.name, "chunk_id": i})

    print(f"Total Chunks: {len(all_chunks)}")
    if len(all_chunks) == 0:
        print("❌ No chunks produced. PDF content empty?")
        return

    # 🔥 NEW — Save chunk store for RAGEngine
    save_chunk_store(all_chunks)

    # ------------------------------------------------------
    # EMBED CHUNKS (Gemini)
    # ------------------------------------------------------
    print("\nGenerating embeddings...")
    vectors = embed_texts(all_chunks)
    print(f"Embedding shape: {vectors.shape}")

    # ------------------------------------------------------
    # BUILD FAISS INDEX
    # ------------------------------------------------------
    dim = vectors.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(vectors)

    # ------------------------------------------------------
    # SAVE INDEX + METADATA
    # ------------------------------------------------------
    Path(INDEX_DIR).mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(INDEX_FILE))
    np.save(META_FILE, np.array(all_metadata, dtype=object), allow_pickle=True)

    print("\n===== INDEX BUILD COMPLETE =====")
    print(f"Saved index to: {INDEX_FILE}")
    print(f"Saved metadata to: {META_FILE}")
    print(f"Saved chunks to: {CHUNK_STORE_FILE}")


if __name__ == "__main__":
    rebuild_index()
