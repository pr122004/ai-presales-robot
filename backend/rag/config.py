import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
PDF_DIR = DATA_DIR / "pdfs"
INDEX_DIR = DATA_DIR / "indexes"

# Chunking parameters
CHUNK_SIZE = 600
CHUNK_OVERLAP = 120

PDF_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FIREBASE_DB_URL = os.getenv("FIREBASE_DB_URL")

# FAISS index file
INDEX_FILE = INDEX_DIR / "car_showroom.index"
META_FILE = INDEX_DIR / "car_showroom_meta.npy"

EMBEDDING_MODEL_NAME = "models/text-embedding-004"
 # Gemini embedding model
