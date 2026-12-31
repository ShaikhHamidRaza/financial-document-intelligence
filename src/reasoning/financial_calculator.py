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