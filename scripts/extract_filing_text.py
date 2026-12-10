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

def identify_statement_tables(soup):
    """Find financial statement tables using required keywords."""
    indexed_tables = []
    for idx, table in enumerate(soup.find_all("table"), start=1):
        table_text = table.get_text(
            separator=" ",
            strip=True
        ).lower()
        
        indexed_tables.append((idx, table, table_text))
    identified = {}
    for name, required_terms in STATEMENTS.items():
        matches = [
            (idx, table)
            for idx, table, table_text in indexed_tables
            if all(term in table_text for term in required_terms)]
        
        if len(matches) != 1:
            found = [idx for idx, _ in matches]
            raise ValueError(
                f"{name}: expected exactly one matching table, "
                f"found {len(matches)}. Table numbers: {found}")
        identified[name] = matches[0]
    return identified

def extract_table_rows(table):
    """Extract table rows and cell metadata."""
    extracted_rows = []
    for row_number, row in enumerate(table.find_all("tr"), start=1):
        if row.find_parent("table") is not table:
            continue
        cells = []
        for cell in row.find_all(["th", "td"]):
            if cell.find_parent("tr") is not row:
                continue
            cells.append({
                "text": cell.get_text(" ", strip=True),
                "colspan": int(cell.get("colspan", 1)),
                "rowspan": int(cell.get("rowspan", 1)), })
        if cells:
            extracted_rows.append({
                "row_number": row_number,
                "cells": cells,})
    return extracted_rows

def validate_statements(data):
    """Check whether required financial metrics were extracted."""
    for name, required_terms in STATEMENTS.items():
        statement_text = " ".join(
            cell["text"].lower()
            for row in data[name]["rows"]
            for cell in row["cells"])
        
        missing = [
            term
            for term in required_terms
            if term not in statement_text]

        if missing:
            raise ValueError(
                f"{name}: missing required metrics {missing}")
            
def clean_text(soup):
    """Remove hidden XBRL metadata and normalize text."""
    for tag in soup.find_all(HIDDEN_XBRL_TAGS):
        tag.decompose()
    xbrl_tags = soup.find_all(
        lambda element: ( element.name and element.name.startswith(("ix:", "xbrli:"))))

    for tag in xbrl_tags:
        tag.unwrap()
        
    text = soup.get_text(separator="\n", strip=True)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n".join(line.strip() for line in text.splitlines() if line.strip())

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    soup = load_filing(INPUT_FILE)
    raw_text = soup.get_text(separator="\n", strip=True)
    identified = identify_statement_tables(soup)

    financial_data = {}
    for name, (table_number, table) in identified.items():
        rows = extract_table_rows(table)
        financial_data[name] = {
            "source_table_number": table_number,
            "total_rows": len(rows),
            "rows": rows,}
        
    validate_statements(financial_data)
    cleaned_text = clean_text(soup)
    TEXT_FILE.write_text(raw_text, encoding="utf-8")
    CLEAN_FILE.write_text(cleaned_text, encoding="utf-8")
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(financial_data, file, indent=4, ensure_ascii=False)
    print("Filing extraction complete:")
    print(f"  Raw text:       {TEXT_FILE}")
    print(f"  Clean text:     {CLEAN_FILE}")
    print(f"  Financial JSON: {JSON_FILE}")

    for name, statement in financial_data.items():
        print(f"  - {name}: {statement['total_rows']} rows "
            f"(table {statement['source_table_number']})")

if __name__ == "__main__":
    main()