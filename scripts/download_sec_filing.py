from pathlib import Path
import requests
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


def download_filing(cik, accession, document, output_path, session):
    accession_clean = accession.replace("-", "")
    cik_num = str(int(cik))

    filing_url = (
        f"https://www.sec.gov/Archives/edgar/data/"
        f"{cik_num}/{accession_clean}/{document}"
    )

    resp = session.get(filing_url, timeout=30)
    resp.raise_for_status()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(resp.content)

def main():
    with requests.Session() as session:
        session.headers.update(HEADERS)

        company_data, accession, document, filing_date = get_latest_10k(CIK, session)

        print(f"Company: {company_data['name']} (CIK {company_data['cik']})")

        download_filing(CIK, accession, document, OUTPUT_FILE, session)

        print(f"Saved {filing_date} 10-K to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
