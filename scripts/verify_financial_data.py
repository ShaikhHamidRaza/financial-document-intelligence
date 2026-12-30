import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "data/processed/apple_financial_normalized.json"
OUTPUT_FILE = BASE_DIR / "data/processed/apple_financial_validation_report.json"