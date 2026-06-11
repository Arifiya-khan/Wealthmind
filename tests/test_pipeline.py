"""
tests/test_pipeline.py
Basic unit and integration tests for WealthMind pipeline.
Run with: pytest tests/
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from ingestion.parser import parse_csv, transactions_to_text_chunks


SAMPLE_CSV = "data/raw/bank_statement_3months.csv"


def test_csv_parsing():
    """CSV parser returns a non-empty list of transaction dicts."""
    if not os.path.exists(SAMPLE_CSV):
        pytest.skip("Sample CSV not found")
    txns = parse_csv(SAMPLE_CSV)
    assert isinstance(txns, list)
    assert len(txns) > 0
    first = txns[0]
    assert "date" in first
    assert "description" in first
    assert "amount" in first
    assert "type" in first
    assert first["type"] in ("CR", "DR")


def test_transaction_chunking():
    """Text chunks are created correctly from transactions."""
    if not os.path.exists(SAMPLE_CSV):
        pytest.skip("Sample CSV not found")
    txns = parse_csv(SAMPLE_CSV)
    chunks = transactions_to_text_chunks(txns, chunk_size=30)
    assert len(chunks) > 0
    assert isinstance(chunks[0], str)
    assert "₹" in chunks[0]


def test_chunk_size():
    """Each chunk contains at most chunk_size transactions."""
    if not os.path.exists(SAMPLE_CSV):
        pytest.skip("Sample CSV not found")
    txns = parse_csv(SAMPLE_CSV)
    chunk_size = 20
    chunks = transactions_to_text_chunks(txns, chunk_size=chunk_size)
    for chunk in chunks:
        lines = [l for l in chunk.strip().split("\n") if l]
        assert len(lines) <= chunk_size


def test_transaction_amounts_positive():
    """All transaction amounts should be positive numbers."""
    if not os.path.exists(SAMPLE_CSV):
        pytest.skip("Sample CSV not found")
    txns = parse_csv(SAMPLE_CSV)
    for t in txns:
        assert t["amount"] >= 0, f"Negative amount found: {t}"


def test_required_fields_present():
    """All required fields exist in every transaction."""
    if not os.path.exists(SAMPLE_CSV):
        pytest.skip("Sample CSV not found")
    required = ["date", "description", "amount", "type", "category"]
    txns = parse_csv(SAMPLE_CSV)
    for t in txns:
        for field in required:
            assert field in t, f"Missing field '{field}' in transaction: {t}"
