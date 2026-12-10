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
