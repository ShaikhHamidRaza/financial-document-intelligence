import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "data" / "raw" / "apple_10k.html"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
TEXT_FILE = OUTPUT_DIR / "apple_10k.txt"
CLEAN_FILE = OUTPUT_DIR / "apple_10k_clean.txt"
JSON_FILE = OUTPUT_DIR / "apple_financial_data.json"

STATEMENTS = {  "income_statement": ["total net sales", "operating income", "net income",],
                "cash_flow_statement": ["operating activities", "investing activities", "financing activities",],
                "balance_sheet": ["total assets", "total liabilities",],}

HIDDEN_XBRL_TAGS = ("ix:header",
                    "ix:hidden",
                    "ix:references",
                    "ix:resources",
                    "ix:relationship",)

def load_filing(file_path):
    """Load and parse the raw SEC filing HTML."""
    if not file_path.exists():
        raise FileNotFoundError(f"Filing not found: {file_path}")
    html = file_path.read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")

    for element in soup(["script", "style", "noscript"]):
        element.decompose()
    return soup