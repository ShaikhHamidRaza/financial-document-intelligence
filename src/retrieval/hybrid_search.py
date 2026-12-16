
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
