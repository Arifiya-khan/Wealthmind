"""
agents/budget_analysis.py
Compares actual spending vs ideal budget benchmarks, identifies overspending.
Uses Google Gemini (free tier).
"""

import os
import json
from typing import Dict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import SystemMessage, HumanMessage

load_dotenv()

BUDGET_BENCHMARKS = {
    "Housing (EMI/Rent)": 30,
    "Food & Groceries": 15,
    "Transport": 10,
    "Utilities & Bills": 5,
    "Entertainment": 5,
    "Shopping": 5,
    "Savings & Investments": 20,
    "Healthcare": 3,
    "Miscellaneous": 7,
}

SYSTEM_PROMPT = """You are a certified financial planner specialising in personal budget analysis.
Given actual spending data and monthly income, compare against ideal budget benchmarks (50/30/20 rule).

Respond ONLY in valid JSON with this exact structure:
{
  "monthly_income": 0,
  "budget_analysis": [
    {
      "category": "...",
      "actual_amount": 0,
      "actual_percentage": 0,
      "benchmark_percentage": 0,
      "status": "on_track | overspending | underspending",
      "variance_amount": 0,
      "insight": "one line insight"
    }
  ],
  "savings_rate": 0,
  "recommended_savings_rate": 20,
  "savings_gap": 0,
  "overspending_categories": ["..."],
  "underspending_categories": ["..."],
  "monthly_surplus_deficit": 0,
  "budget_score": 0,
  "budget_grade": "A/B/C/D/F",
  "top_recommendations": ["...", "...", "..."],
  "summary": "2-3 sentence plain English summary"
}
Budget score is 0-100. Grade: A=90+, B=75+, C=60+, D=45+, F=below 45."""


def run_budget_analysis(expense_data: Dict, monthly_income: float, model_name: str = None) -> Dict:
    model = model_name or os.getenv("MODEL_NAME", "gemini-1.5-flash")
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)

    prompt = f"""
Monthly Income: ₹{monthly_income:,.0f}

Actual Category Spending:
{json.dumps(expense_data.get('category_totals', {}), indent=2)}

Total Spend: ₹{expense_data.get('total_spend', 0):,.0f}
Total Income: ₹{expense_data.get('total_income', 0):,.0f}
Net Cashflow: ₹{expense_data.get('net_cashflow', 0):,.0f}

Needs vs Wants: {expense_data.get('needs_vs_wants_ratio', 'N/A')}

Budget Benchmarks (% of monthly income):
{json.dumps(BUDGET_BENCHMARKS, indent=2)}

Perform a detailed budget analysis.
"""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt),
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

    result["agent"] = "budget_analysis"
    return result