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

def dense_search(query, model, collection):
    if not isinstance(query, str) or not query.strip():
        return []

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(RETRIEVAL_K, total_chunks),
        include=["documents", "metadatas", "distances"]
    )

    return [
        {
            "chunk_id": chunk_id,
            "text": results["documents"][0][index],
            "metadata": results["metadatas"][0][index] or {},
            "score": results["distances"][0][index]
        }
        for index, chunk_id in enumerate(results["ids"][0])
    ]
    
    def main():
    model = load_embedding_model()
    collection = load_collection()

    print(f"Dense Search ready. Indexed chunks: {collection.count()}")
    print("Enter 'exit' to stop.")

    while True:
        query = input("\nQuestion: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        results = dense_search(query, model, collection)

        if not results:
            print("No matching chunks found.")
            continue

        for rank, result in enumerate(results, start=1):
            print(f"\n[{rank}] {result['chunk_id']}")
            print(f"Distance: {result['score']:.4f}")
            print(f"Metadata: {result['metadata']}")
            print(f"Text: {result['text'][:700]}")


if __name__ == "__main__":
    main()