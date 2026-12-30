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