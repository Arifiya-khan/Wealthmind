"""
ingestion/parser.py
Parses bank statements from CSV or PDF into a standard list of transaction dicts.
"""

import pandas as pd
import pdfplumber
import re
from pathlib import Path
from typing import List, Dict


def parse_csv(filepath: str) -> List[Dict]:
    """Parse a CSV bank statement into standard transaction dicts."""
    df = pd.read_csv(filepath)

    # Normalise column names to lowercase
    df.columns = [c.strip().lower() for c in df.columns]

    # Map common column name variants
    col_map = {
        "date": ["date", "txn_date", "transaction_date", "value_date"],
        "description": ["description", "narration", "particulars", "remarks"],
        "amount": ["amount", "debit_amount", "credit_amount"],
        "type": ["type", "txn_type", "dr/cr"],
        "balance": ["balance", "closing_balance", "running_balance"],
        "category": ["category"],
    }

    def find_col(candidates):
        for c in candidates:
            if c in df.columns:
                return c
        return None

    date_col = find_col(col_map["date"])
    desc_col = find_col(col_map["description"])
    amt_col = find_col(col_map["amount"])
    type_col = find_col(col_map["type"])
    bal_col = find_col(col_map["balance"])
    cat_col = find_col(col_map["category"])

    transactions = []
    for _, row in df.iterrows():
        txn = {
            "date": str(row[date_col]) if date_col else "",
            "description": str(row[desc_col]) if desc_col else "",
            "amount": float(row[amt_col]) if amt_col else 0.0,
            "type": str(row[type_col]).upper() if type_col else "DR",
            "balance": float(row[bal_col]) if bal_col else 0.0,
            "category": str(row[cat_col]) if cat_col else "Uncategorized",
        }
        transactions.append(txn)

    return transactions


def parse_pdf(filepath: str) -> List[Dict]:
    """
    Parse a PDF bank statement.
    Handles HDFC/SBI style statements with tabular data.
    """
    transactions = []

    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                if not table:
                    continue
                # Skip header row if present
                for row in table:
                    if not row or len(row) < 3:
                        continue
                    # Skip header rows
                    if any(h in str(row[0]).lower() for h in ["date", "narration", "sl no"]):
                        continue
                    try:
                        date_val = str(row[0]).strip()
                        desc_val = str(row[1]).strip() if len(row) > 1 else ""
                        amt_val = str(row[2]).strip() if len(row) > 2 else "0"

                        # Clean amount - remove commas and currency symbols
                        amt_clean = re.sub(r"[^\d.]", "", amt_val)
                        amount = float(amt_clean) if amt_clean else 0.0

                        # Determine DR/CR from description or separate column
                        txn_type = "CR" if any(k in desc_val.upper() for k in ["CREDIT", "SALARY", "NEFT IN", "IMPS IN"]) else "DR"
                        if len(row) > 4:
                            type_hint = str(row[4]).upper()
                            if "CR" in type_hint:
                                txn_type = "CR"
                            elif "DR" in type_hint:
                                txn_type = "DR"

                        if date_val and desc_val and amount > 0:
                            transactions.append({
                                "date": date_val,
                                "description": desc_val,
                                "amount": amount,
                                "type": txn_type,
                                "balance": 0.0,
                                "category": "Uncategorized",
                            })
                    except (ValueError, IndexError):
                        continue

    return transactions


def parse_statement(filepath: str) -> List[Dict]:
    """Auto-detect file type and parse accordingly."""
    path = Path(filepath)
    if path.suffix.lower() == ".csv":
        return parse_csv(filepath)
    elif path.suffix.lower() == ".pdf":
        return parse_pdf(filepath)
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}. Use CSV or PDF.")


def transactions_to_text_chunks(transactions: List[Dict], chunk_size: int = 30) -> List[str]:
    """
    Convert transaction list into text chunks suitable for embedding.
    Each chunk covers `chunk_size` transactions.
    """
    chunks = []
    for i in range(0, len(transactions), chunk_size):
        batch = transactions[i: i + chunk_size]
        lines = []
        for t in batch:
            direction = "credited" if t["type"] == "CR" else "debited"
            lines.append(
                f"On {t['date']}, ₹{t['amount']:.2f} was {direction} "
                f"for '{t['description']}' (category: {t['category']}, balance: ₹{t['balance']:.2f})"
            )
        chunks.append("\n".join(lines))
    return chunks
