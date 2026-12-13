
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

BASE_DIR = Path(__file__).resolve().parents[2]
CHUNKS_FILE = BASE_DIR / "data" / "processed" / "apple_chunks.json"
TOP_K = 5


def tokenize(text):
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

def load_documents():
    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(f"Chunk file not found: {CHUNKS_FILE}")

    try:
        chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON file: {error}") from error

    if not isinstance(chunks, list) or not chunks:
        raise ValueError("No chunks found. Run the chunker first.")

    unique_chunks = []
    seen_ids = set()

    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue

        chunk_id = chunk.get("chunk_id")
        text = chunk.get("text")
        metadata = chunk.get("metadata", {})

        if not isinstance(chunk_id, str) or not chunk_id.strip():
            continue
        if not isinstance(text, str) or not text.strip():
            continue
        if not isinstance(metadata, dict):
            continue
        if chunk_id in seen_ids:
            continue

        seen_ids.add(chunk_id)
        unique_chunks.append(chunk)

    if not unique_chunks:
        raise ValueError("No valid document chunks found.")

    return unique_chunks

def build_bm25(chunks):
    if not chunks:
        raise ValueError("Cannot build BM25 with empty chunks.")

    corpus = [tokenize(chunk["text"]) for chunk in chunks]
    return BM25Okapi(corpus)

def search_documents(query, chunks, bm25, top_k=TOP_K):
    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: (-float(scores[i]), i)
    )

    results = []

    for index in ranked_indices:
        if len(results) >= top_k:
            break

        if scores[index] <= 0:
            continue

        chunk = chunks[index]

        results.append({
            "chunk_id": chunk["chunk_id"],
            "score": float(scores[index]),
            "text": chunk["text"],
            "metadata": chunk["metadata"]
        })

    return results

def main():
    chunks = load_documents()
    bm25 = build_bm25(chunks)

    print("BM25 search ready.")
    print(f"Loaded chunks: {len(chunks)}")
    print(f"Top K: {TOP_K}")
    print("Enter 'exit' to stop.")

    try:
        while True:
            query = input("\nEnter your question: ").strip()

            if query.lower() in {"exit", "quit"}:
                print("Search stopped.")
                break

            if not query:
                print("Please enter a question.")
                continue

            results = search_documents(query, chunks, bm25)

            if not results:
                print("No matching documents found.")
                continue

            for rank, result in enumerate(results, start=1):
                print(f"\nRank: {rank}")
                print(f"Chunk ID: {result['chunk_id']}")
                print(f"Score: {result['score']:.4f}")
                print(f"Metadata: {result['metadata']}")
                print(f"Text: {result['text'][:500]}")

    except (KeyboardInterrupt, EOFError):
        print("\nSearch stopped.")


if __name__ == "__main__":
    main()
