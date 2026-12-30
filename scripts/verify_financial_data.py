import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "data/processed/apple_financial_normalized.json"
OUTPUT_FILE = BASE_DIR / "data/processed/apple_financial_validation_report.json"
def load_data():
    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_values(data, statement, metric):
    try:
        item = data["statements"][statement]["metrics"][metric]

        if item["status"] != "success":
            return {}

        return { int(year): float(value)
            for year, value in item["values"].items() }
        
    except KeyError:
        return {}

def calculate_percentage(profit, revenue):
    if profit is None or revenue in (None, 0):
        return None

    return round((profit / revenue) * 100, 2)

def calculate_growth(current, previous):
    if current is None or previous in (None, 0):
        return None
    
    return round(((current - previous) / abs(previous)) * 100, 2)
def main():
    data = load_data()

    results = {}
    checks = []

    revenue = get_values(data, "income_statement", "total_net_sales")
    cost = get_values(data, "income_statement", "total_cost_of_sales")
    gross_profit = get_values(data, "income_statement", "gross_margin")
    operating_income = get_values(data, "income_statement", "operating_income")
    net_income = get_values(data, "income_statement", "net_income")

    operating_cash_flow = get_values(data, "cash_flow_statement", "operating_cash_flow")
    assets = get_values(data, "balance_sheet", "total_assets")
    liabilities = get_values(data, "balance_sheet", "total_liabilities")
    equity = get_values(data, "balance_sheet", "total_shareholders_equity")

    years = sorted(revenue.keys(), reverse=True)

    for year in years:
        if all(year in values for values in (cost, gross_profit)):
            difference = gross_profit[year] - (revenue[year] - cost[year])
            checks.append(abs(difference) <= 0.01)

        if all(year in values for values in (assets, liabilities, equity)):
            difference = assets[year] - liabilities[year] - equity[year]
            checks.append(abs(difference) <= 0.01)

    for index, year in enumerate(years):
        previous_year = ( years[index + 1] if index + 1 < len(years) else None )

        results[str(year)] = {"revenue": revenue.get(year),
            "gross_profit": gross_profit.get(year),
            "operating_income": operating_income.get(year),
            "net_income": net_income.get(year),
            "gross_profit_margin": calculate_percentage(gross_profit.get(year), revenue.get(year)),
            "operating_profit_margin": calculate_percentage(operating_income.get(year), revenue.get(year)),
            "net_profit_margin": calculate_percentage(net_income.get(year), revenue.get(year)),
            "revenue_growth": calculate_growth(revenue.get(year),
                revenue.get(previous_year) if previous_year else None),
            "operating_cash_flow": operating_cash_flow.get(year)}
        passed = sum(checks)
    failed = len(checks) - passed

    report = {
        "company": data["company"],
        "currency": "USD",
        "unit": "millions",
        "verification_status": ("not_run" if not checks else "passed" if failed == 0
                                else "failed"),
        "financial_metrics": results,
        "validation": {"total_checks": len(checks), "passed": passed,"failed": failed}}

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nFinancial Data Verification")
    print("Total checks:", len(checks))
    print("Passed:", passed)
    print("Failed:", failed)
    print("Status:", report["verification_status"])
    print("Saved:", OUTPUT_FILE)

if __name__ == "__main__":
    main()