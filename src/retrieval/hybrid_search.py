
from src.retrieval.bm25_search import (
    load_documents,
    build_bm25,
    bm25_search)
from src.retrieval.dense_search import (
    load_embedding_model,
    load_collection,
    dense_search)

FINAL_K = 5
RRF_K = 60


def load_chunks():
    return load_documents()

def reciprocal_rank_fusion(bm25_results, dense_results):
    scores = {}
    chunk_lookup = {}

    for results in (bm25_results, dense_results):
        for rank, chunk in enumerate(results, start=1):
            chunk_id = chunk["chunk_id"]

            scores[chunk_id] = scores.get(chunk_id, 0) + (
                1 / (RRF_K + rank))
            chunk_lookup[chunk_id] = chunk

    ranked_ids = sorted(scores,key=lambda chunk_id: scores[chunk_id],reverse=True)

    return [
        {**chunk_lookup[chunk_id], "rrf_score": scores[chunk_id]}
        for chunk_id in ranked_ids[:FINAL_K]]


def main():
    chunks = load_chunks()
    bm25 = build_bm25(chunks)
    model = load_embedding_model()
    collection = load_collection()

    print("Hybrid Retrieval Ready!")
    print("Indexed chunks:", len(chunks))
    print("Enter 'exit' to stop.")

    while True:
        query = input("\nQuestion: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        if not query:
            continue

        keyword_results = bm25_search(query, chunks, bm25)
        semantic_results = dense_search(query, model, collection)

        final_results = reciprocal_rank_fusion(
            keyword_results,
            semantic_results
        )

        if not final_results:
            print("No matching chunks found.")
            continue

        for rank, result in enumerate(final_results, start=1):
            print(f"\nRank: {rank}")
            print("Chunk ID:", result["chunk_id"])
            print("RRF Score:", round(result["rrf_score"], 6))
            print("Metadata:", result.get("metadata", {}))
            print("Text:", result["text"][:700])


if __name__ == "__main__":
    main()

