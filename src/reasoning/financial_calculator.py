import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_FILE = BASE_DIR / "data/processed/apple_financial_normalized.json"
VERIFIED_FILE = BASE_DIR / "data/processed/apple_verified_financial_data.json"

def load_json(file_path):
    with open(file_path, encoding="utf-8") as file:
        return json.load(file)

def load_financial_data():
    return load_json(DATA_FILE)

def load_verified_data():
    return load_json(VERIFIED_FILE)

def get_metric(data, statement, metric, year):
    try:
        item = data["statements"][statement]["metrics"][metric]
        if item["status"] != "success":
            return None

        return item["values"].get(str(year))
    except KeyError:
        return None

def get_capex(data, year):
    for row in data.get("capital_expenditure_source_rows", []):
        if row[0].strip() == "Payments for acquisition of property, plant and equipment":
            raw = row[year_index(year)].strip()
            return abs( float(raw.replace("(", "").replace(")", "").replace(",", "")))
    return None

def year_index(year):
    return {2026: 1, 2025: 4, 2024: 7}.get(year, 1)

def calculate_growth(current, previous):
    if current is None or previous in (None, 0):
        return None
    return round(
        (current - previous) / abs(previous) * 100, 2)

def calculate_margin(profit, revenue):
    if profit is None or revenue in (None, 0):
        return None
    return round(profit / revenue * 100, 2)

def calculate_financial_metrics(data, verified, year, previous_year):

    income = "income_statement"
    cash = "cash_flow_statement"
    get = lambda statement, metric, y: get_metric( data, statement, metric, y)

    revenue = get(income, "total_net_sales", year)
    previous_revenue = get(income, "total_net_sales", previous_year)

    gross_profit = get(income, "gross_margin", year)
    operating_income = get(income, "operating_income", year)
    net_income = get(income, "net_income", year)
    operating_cash_flow = get(cash, "operating_cash_flow", year)
    capex = get_capex(verified, year)

    free_cash_flow = (
        operating_cash_flow - capex
        if operating_cash_flow is not None and capex is not None else None)

    return {
        "company": data["company"],
        "fiscal_year": year,
        "comparison_year": previous_year,
        "revenue": revenue,
        "revenue_growth": calculate_growth(revenue, previous_revenue),
        "gross_profit": gross_profit,
        "gross_profit_margin": calculate_margin(gross_profit, revenue),
        "operating_profit_margin": calculate_margin(operating_income, revenue),
        "net_profit_margin": calculate_margin(net_income, revenue),
        "operating_cash_flow": operating_cash_flow,
        "capital_expenditure": capex,
        "free_cash_flow": free_cash_flow,
    }

def main():

    data = load_json(DATA_FILE)
    verified = load_json(VERIFIED_FILE)

    results = calculate_financial_metrics( data, verified, 2026, 2025)

    print("\nAPPLE FINANCIAL REPORT")
    print("=" * 40)
    
    for metric, value in results.items():
        print(f"{metric}: {value}")

if __name__ == "__main__":
    main()