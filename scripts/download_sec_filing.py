from pathlib import Path

CIK = "0000320193"
HEADERS = {
    "User-Agent": "FinancialRAGProject contact YOUR_EMAIL"
}

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "raw" / "apple_10k.html"

def get_latest_10k(cik, session):
    submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    resp = session.get(submissions_url, timeout=30)
    resp.raise_for_status()

    company_data = resp.json()
    recent = company_data["filings"]["recent"]

    for form, accession, document, filing_date in zip(
        recent["form"],
        recent["accessionNumber"],
        recent["primaryDocument"],
        recent["filingDate"]
    ):
        if form == "10-K":
            return company_data, accession, document, filing_date

    raise ValueError(f"No 10-K filing found for CIK {cik}")
