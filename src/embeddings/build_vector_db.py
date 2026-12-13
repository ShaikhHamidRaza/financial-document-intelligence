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
    if not path.exists():
        raise FileNotFoundError(f"Chunk file not found: {path}")

    chunks = json.loads(path.read_text(encoding="utf-8"))
    if not chunks:
        raise ValueError("No chunks found. Run the chunker first.")
    ids = [chunk["chunk_id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs found.")
    if any(not text.strip() for text in documents):
        raise ValueError("Empty document found in chunks.")
    return ids, documents, metadatas

def build_embeddings(documents, model_name):
    model = SentenceTransformer(model_name)
    embeddings = model.encode( documents, show_progress_bar=True, normalize_embeddings=True,)
    print(f"Generated embeddings for {len(embeddings)} documents.")
    return embeddings.tolist()

def upsert_collection(client, collection_name, ids, documents, embeddings, metadatas):
    collection = client.get_or_create_collection(
        name=collection_name, metadata={"hnsw:space": "cosine"},)

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,)

    return collection


def main():
    ids, documents, metadatas = load_chunks(CHUNKS_FILE)

    embeddings = build_embeddings(documents, MODEL_NAME)

    client = chromadb.PersistentClient(
        path=str(DB_DIR)
    )

    collection = upsert_collection(
        client,
        COLLECTION_NAME,
        ids,
        documents,
        embeddings,
        metadatas,
    )

    print(f"Vector database updated successfully.")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Total stored chunks: {collection.count()}")


if __name__ == "__main__":
    main()
