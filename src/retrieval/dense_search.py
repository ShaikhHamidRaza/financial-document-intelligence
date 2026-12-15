from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BASE_DIR / "data" / "chroma_db"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "apple_10k"
RETRIEVAL_K = 20
def load_embedding_model():
    return SentenceTransformer(MODEL_NAME)

def load_collection():
    if not DB_DIR.exists():
        raise FileNotFoundError(f"ChromaDB not found: {DB_DIR}")

    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_collection(name=COLLECTION_NAME)

def load_collection():
    if not DB_DIR.exists():
        raise FileNotFoundError(f"ChromaDB not found: {DB_DIR}")

    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_collection(name=COLLECTION_NAME)