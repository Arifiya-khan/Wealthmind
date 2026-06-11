"""
agents/expense_parser.py
Parses and categorises raw transactions, computes per-category totals.
Uses Google Gemini (free tier).
"""

import os
import json
from typing import List, Dict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import SystemMessage, HumanMessage

load_dotenv()


SYSTEM_PROMPT = """You are an expert financial analyst specialising in expense categorisation.
Given a list of bank transactions, you will:
1. Verify and correct categories where needed
2. Compute total spend per category
3. Identify top 5 spending categories
4. Flag any unusual or one-time large expenses (above ₹5000)
5. Separate needs (rent, EMI, groceries, utilities) vs wants (dining, entertainment, shopping)

Respond ONLY in valid JSON with this exact structure:
{
  "category_totals": {"Category Name": total_amount},
  "top_5_categories": [{"category": "...", "amount": 0, "percentage": 0}],
  "needs_total": 0,
  "wants_total": 0,
  "needs_vs_wants_ratio": "X% needs / Y% wants",
  "flagged_transactions": [{"date": "...", "description": "...", "amount": 0, "reason": "..."}],
  "total_spend": 0,
  "total_income": 0,
  "net_cashflow": 0,
  "summary": "2-3 sentence plain English summary"
}"""


def run_expense_parser(transactions: List[Dict], model_name: str = None) -> Dict:
    model = model_name or os.getenv("MODEL_NAME", "gemini-1.5-flash")
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)

    txn_lines = []
    for t in transactions:
        direction = "CR" if t["type"] == "CR" else "DR"
        txn_lines.append(
            f"{t['date']} | {direction} | ₹{t['amount']:.0f} | {t['description']} | {t['category']}"
        )
    txn_text = "\n".join(txn_lines)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Analyse these {len(transactions)} transactions:\n\n{txn_text}"),
    ]

    response = llm.invoke(messages)
    raw = response.content.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"raw_response": raw, "error": "Failed to parse JSON"}

    result["agent"] = "expense_parser"
    return result