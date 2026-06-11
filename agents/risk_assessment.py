"""
agents/risk_assessment.py
Assesses financial health, cashflow risk, and emergency fund adequacy.
Uses Google Gemini (free tier).
"""

import os
import json
from typing import Dict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import SystemMessage, HumanMessage

load_dotenv()

SYSTEM_PROMPT = """You are a financial risk analyst specialising in personal finance health assessment.
Given budget and spending data, assess the person's financial risk profile.

Respond ONLY in valid JSON with this exact structure:
{
  "risk_profile": "Low | Medium | High | Critical",
  "overall_risk_score": 0,
  "cashflow_risk": {
    "score": 0,
    "level": "Low|Medium|High",
    "monthly_surplus": 0,
    "runway_months": 0,
    "insight": "..."
  },
  "debt_burden": {
    "emi_amount": 0,
    "emi_to_income_ratio": 0,
    "status": "Healthy | Caution | Danger",
    "insight": "..."
  },
  "emergency_fund": {
    "current_balance": 0,
    "recommended_amount": 0,
    "months_covered": 0,
    "status": "Adequate | Insufficient | Critical",
    "shortfall": 0,
    "insight": "..."
  },
  "spending_risks": [
    {"risk": "...", "severity": "Low|Medium|High", "description": "..."}
  ],
  "positive_signals": ["...", "..."],
  "red_flags": ["...", "..."],
  "risk_mitigation_steps": ["...", "...", "..."],
  "summary": "2-3 sentence plain English summary"
}
Risk score is 0-100 where 0=no risk, 100=critical risk."""


def run_risk_assessment(budget_data: Dict, expense_data: Dict, current_balance: float, model_name: str = None) -> Dict:
    model = model_name or os.getenv("MODEL_NAME", "gemini-1.5-flash")
    llm = ChatGoogleGenerativeAI(model=model, temperature=0)

    monthly_income = budget_data.get("monthly_income", 85000)
    monthly_expenses = expense_data.get("total_spend", 0) / 3
    savings_rate = budget_data.get("savings_rate", 0)
    budget_grade = budget_data.get("budget_grade", "C")

    prompt = f"""
Financial Profile:
- Monthly Income: ₹{monthly_income:,.0f}
- Average Monthly Expenses: ₹{monthly_expenses:,.0f}
- Current Account Balance: ₹{current_balance:,.0f}
- Savings Rate: {savings_rate}%
- Budget Grade: {budget_grade}

Budget Analysis:
{json.dumps(budget_data.get('budget_analysis', []), indent=2)}

Overspending Categories: {budget_data.get('overspending_categories', [])}
Monthly Surplus/Deficit: ₹{budget_data.get('monthly_surplus_deficit', 0):,.0f}

Category Totals (3 months):
{json.dumps(expense_data.get('category_totals', {}), indent=2)}

Flagged Transactions: {json.dumps(expense_data.get('flagged_transactions', []), indent=2)}

Assess the financial risk profile comprehensively.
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

    result["agent"] = "risk_assessment"
    return result