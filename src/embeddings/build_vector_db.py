import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parents[2]
CHUNKS_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"
DB_DIR = BASE_DIR / "data" / "chroma_db"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "apple_10k"

def load_chunks(path):
    """Load chunk IDs, documents, and metadata from JSON."""
    if not path.exists():
        raise FileNotFoundError(f"Chunks not found: {path}")

    chunks = json.loads(path.read_text(encoding="utf-8"))

    if not chunks:
        raise ValueError("Chunk file is empty. Run the chunker first.")

    ids = [chunk["chunk_id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    return ids, documents, metadatas
