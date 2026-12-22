
from src.retrieval import hybrid_search, dense_search
from src.rag.context_builder import build_context
from src.rag.prompt_builder import build_prompt
from src.rag.llm import generate_answer

from src.reasoning.financial_calculator import (
    load_financial_data,
    load_verified_data,
    calculate_financial_metrics
)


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
        "These values were calculated using the project's financial data files."
    ]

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
