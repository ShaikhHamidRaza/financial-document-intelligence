
from src.retrieval import hybrid_search, dense_search
from src.rag.context_builder import build_context
from src.rag.prompt_builder import build_prompt
from src.rag.llm import generate_answer
from src.reasoning.financial_calculator import (
    load_financial_data,
    load_verified_data,
    calculate_financial_metrics)

def build_financial_context(metrics):
    percentage_metrics = [
        "revenue_growth",
        "gross_profit_growth",
        "operating_income_growth",
        "net_income_growth",
        "gross_profit_margin",
        "operating_profit_margin",
        "net_profit_margin",
        "free_cash_flow_growth"
    ]

    financial_context = [
        "FINANCIAL CALCULATIONS",
        f"Company: {metrics['company']}",
        f"Fiscal Year: {metrics['fiscal_year']}",
        f"Comparison Year: {metrics['comparison_year']}",
        "All monetary values are in USD millions.",
        "These values were calculated using the project's financial data files."]

    for key, value in metrics.items():
        if key in ["company", "fiscal_year", "comparison_year"]:
            continue

        if value is None:
            formatted_value = "N/A"
        elif key in percentage_metrics:
            formatted_value = f"{value:.2f}%"
        else:
            formatted_value = f"{value:,.2f}"
        financial_context.append(f"{key}: {formatted_value}")
    return "\n".join(financial_context)

def initialize_rag():
    chunks = hybrid_search.load_chunks()
    bm25 = hybrid_search.build_bm25(chunks)

    model = dense_search.load_embedding_model()
    collection = dense_search.load_collection()

    financial_data = load_financial_data()
    verified_data = load_verified_data()
    financial_metrics = calculate_financial_metrics(
        financial_data, verified_data, year=2026, previous_year=2025)

    print("RAG system initialized successfully.")
    print("Indexed chunks:", len(chunks))
    print("Financial reasoning engine initialized.")
    return chunks, bm25, model, collection, financial_metrics

def answer_question(
    question,
    chunks,
    bm25,
    model,
    collection,
    financial_metrics):
    bm25_results = hybrid_search.bm25_search(
        question, chunks, bm25)

    dense_results = hybrid_search.dense_search(
        question, model, collection)

    retrieved_chunks = hybrid_search.reciprocal_rank_fusion(
        bm25_results, dense_results)
    if not retrieved_chunks:
        return {
            "answer": (
                "I could not find relevant evidence "
                "in the available Apple 10-K chunks."),
            "sources": []}

    document_context = build_context(retrieved_chunks)
    financial_context = build_financial_context(
        financial_metrics)
    context = document_context + "\n\n" + financial_context
    prompt = build_prompt(question, context)
    answer = generate_answer(prompt)
    sources = [{
            "chunk_id": chunk["chunk_id"],
            "rrf_score": chunk.get("rrf_score")} 
        for chunk in retrieved_chunks]
    return {
        "answer": answer,
        "sources": sources}

def main():
    (
        chunks,
        bm25,
        model,
        collection,
        financial_metrics
    ) = initialize_rag()

    print("\nFinancial Document Intelligence — RAG")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Ask a question: ").strip()

        if question.lower() in {"exit", "quit"}:
            break

        if not question:
            print("Please enter a question.\n")
            continue

        try:
            result = answer_question(
                question,
                chunks,
                bm25,
                model,
                collection,
                financial_metrics)
            print("\n--- ANSWER ---")
            print(result["answer"])
            print("\n--- SOURCES ---")

            for source in result["sources"]:
                print("Chunk ID:", source["chunk_id"])
                print("RRF Score:", source["rrf_score"])
            print("\n" + "-" * 60 + "\n")
        except Exception as error:
            print("RAG error:", error)

if __name__ == "__main__":
    main()
