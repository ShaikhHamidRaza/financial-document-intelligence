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

def build_embeddings(documents, model_name):
    """Convert documents into normalized embedding vectors."""
    model = SentenceTransformer(model_name)
    embeddings = model.encode(documents, show_progress_bar=True, normalize_embeddings=True,
            ).tolist()
    print(f"Encoded {len(embeddings)} documents "f"({len(embeddings[0])}d vectors)")
    return embeddings


def upsert_collection(client, collection_name, ids, documents, embeddings, metadatas):
    """Create or update a persistent ChromaDB collection."""
    collection = client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},)

    existing = collection.get(ids=ids)
    if existing["ids"]:
        collection.delete(ids=existing["ids"])
    collection.add(ids=ids, documents=documents, embeddings=embeddings,metadatas=metadatas,)
    return collection
