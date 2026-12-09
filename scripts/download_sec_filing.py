from pathlib import Path

CIK = "0000320193"
HEADERS = {
    "User-Agent": "FinancialRAGProject contact YOUR_EMAIL"
}

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "raw" / "apple_10k.html"