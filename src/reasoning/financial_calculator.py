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