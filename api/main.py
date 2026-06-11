"""
api/main.py
FastAPI application exposing WealthMind endpoints.
"""

import os
import tempfile
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from ingestion.parser import parse_statement, transactions_to_text_chunks
from rag.vectorstore import build_vectorstore
from graph.workflow import workflow
from reports.generator import format_report, save_report_json, format_text_summary

load_dotenv()

app = FastAPI(
    title="WealthMind API",
    description="Multi-agent personal finance advisor powered by LangGraph + LangChain",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response schemas ─────────────────────────────────────────────────

class AnalyseResponse(BaseModel):
    status: str
    report: dict
    text_summary: str


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "message": "WealthMind API is running",
        "docs": "/docs",
        "endpoints": ["/analyze", "/health"],
    }


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/analyze", response_model=AnalyseResponse)
async def analyze(
    file: UploadFile = File(..., description="Bank statement CSV or PDF"),
    monthly_income: float = Form(85000, description="Monthly take-home income in ₹"),
    current_balance: float = Form(45000, description="Current account balance in ₹"),
):
    """
    Upload a bank statement (CSV or PDF) and get a complete financial analysis.

    Returns:
    - Expense categorisation and top spending areas
    - Budget analysis vs 50/30/20 benchmarks
    - Risk assessment and financial health score
    - Personalised investment recommendations
    """
    # Validate file type
    if not file.filename.endswith((".csv", ".pdf")):
        raise HTTPException(400, detail="Only CSV and PDF files are supported.")

    # Save uploaded file temporarily
    suffix = ".csv" if file.filename.endswith(".csv") else ".pdf"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # 1. Parse the statement
        print(f"[API] Parsing {file.filename}...")
        transactions = parse_statement(tmp_path)
        if not transactions:
            raise HTTPException(400, detail="No transactions found in the uploaded file.")

        print(f"[API] Parsed {len(transactions)} transactions")

        # 2. Build RAG vectorstore
        chunks = transactions_to_text_chunks(transactions)
        build_vectorstore(chunks)

        # 3. Run the LangGraph multi-agent workflow
        print("[API] Starting multi-agent workflow...")
        initial_state = {
            "transactions": transactions,
            "monthly_income": monthly_income,
            "current_balance": current_balance,
            "expense_data": None,
            "budget_data": None,
            "risk_data": None,
            "investment_data": None,
            "report": None,
            "error": None,
        }

        final_state = workflow.invoke(initial_state)
        report = final_state.get("report", {})

        # 4. Format and save report
        report = format_report(report)
        save_report_json(report)
        text_summary = format_text_summary(report)

        return AnalyseResponse(
            status="success",
            report=report,
            text_summary=text_summary,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, detail=f"Analysis failed: {str(e)}")
    finally:
        os.unlink(tmp_path)


@app.post("/analyze/demo")
async def analyze_demo():
    """
    Run analysis on the built-in sample data (no file upload needed).
    Great for testing and demos.
    """
    sample_path = "./data/raw/bank_statement_3months.csv"
    if not os.path.exists(sample_path):
        raise HTTPException(404, detail="Sample data not found. Add bank_statement_3months.csv to data/raw/")

    from ingestion.parser import parse_statement, transactions_to_text_chunks
    transactions = parse_statement(sample_path)
    chunks = transactions_to_text_chunks(transactions)
    build_vectorstore(chunks)

    initial_state = {
        "transactions": transactions,
        "monthly_income": 85000.0,
        "current_balance": 76518.0,
        "expense_data": None,
        "budget_data": None,
        "risk_data": None,
        "investment_data": None,
        "report": None,
        "error": None,
    }

    final_state = workflow.invoke(initial_state)
    report = format_report(final_state.get("report", {}))
    text_summary = format_text_summary(report)

    return {"status": "success", "report": report, "text_summary": text_summary}
