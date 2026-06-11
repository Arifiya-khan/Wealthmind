"""
agents/investment_advisory.py
Generates personalised investment recommendations based on financial profile.
Uses Google Gemini (free tier).
"""

import os
import json
from typing import Dict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import SystemMessage, HumanMessage

load_dotenv()

SYSTEM_PROMPT = """You are a SEBI-registered investment advisor specialising in personal finance for Indian retail investors.
Given a complete financial profile, provide personalised, actionable investment recommendations.

Focus on:
1. Asset allocation suited to their risk profile
2. Specific Indian investment instruments (MF, PPF, NPS, FD, Stocks, Gold)
3. Tax-saving opportunities (80C, 80D, 80CCD)
4. Short-term vs long-term goals
5. SIP recommendations with specific amounts

Respond ONLY in valid JSON with this exact structure:
{
  "investor_profile": "Conservative | Moderate | Aggressive",
  "investable_surplus": 0,
  "current_investments": {
    "monthly_sip": 0,
    "assessment": "..."
  },
  "recommended_allocation": [
    {
      "instrument": "...",
      "type": "Equity|Debt|Hybrid|Tax-saving|Emergency",
      "recommended_amount": 0,
      "percentage": 0,
      "rationale": "...",
      "specific_suggestion": "..."
    }
  ],
  "tax_saving_opportunities": [
    {
      "section": "80C / 80D / etc",
      "instrument": "...",
      "max_deduction": 0,
      "current_utilization": 0,
      "gap": 0,
      "action": "..."
    }
  ],
  "emergency_fund_action": {
    "required": true,
    "target_amount": 0,
    "monthly_contribution": 0,
    "suggested_instrument": "Liquid MF / High-yield Savings"
  },
  "short_term_goals": ["...", "..."],
  "long_term_goals": ["...", "..."],
  "immediate_actions": ["...", "...", "..."],
  "monthly_investment_plan": {
    "total_to_invest": 0,
    "breakdown": {"instrument": 0}
  },
  "summary": "2-3 sentence plain English summary"
}"""


def run_investment_advisory(risk_data: Dict, budget_data: Dict, expense_data: Dict, model_name: str = None) -> Dict:
    model = model_name or os.getenv("MODEL_NAME", "gemini-1.5-flash")
    llm = ChatGoogleGenerativeAI(model=model, temperature=0.2)

    monthly_income = budget_data.get("monthly_income", 85000)
    surplus = budget_data.get("monthly_surplus_deficit", 0)
    risk_profile = risk_data.get("risk_profile", "Medium")
    savings_rate = budget_data.get("savings_rate", 0)
    existing_sip = expense_data.get("category_totals", {}).get("Investment - SIP", 0) / 3

    prompt = f"""
Financial Profile:
- Monthly Income: ₹{monthly_income:,.0f}
- Monthly Surplus: ₹{surplus:,.0f}
- Risk Profile: {risk_profile}
- Current Savings Rate: {savings_rate}%
- Current Monthly SIP: ₹{existing_sip:,.0f}

Risk Assessment Summary:
- Overall Risk Score: {risk_data.get('overall_risk_score', 50)}/100
- Emergency Fund Status: {risk_data.get('emergency_fund', {}).get('status', 'Unknown')}
- Debt Burden Status: {risk_data.get('debt_burden', {}).get('status', 'Unknown')}
- Red Flags: {risk_data.get('red_flags', [])}
- Positive Signals: {risk_data.get('positive_signals', [])}

Budget Grade: {budget_data.get('budget_grade', 'C')}
Overspending in: {budget_data.get('overspending_categories', [])}

Top Expense Categories:
{json.dumps(expense_data.get('top_5_categories', []), indent=2)}

Generate personalised investment recommendations for an Indian urban professional.
Consider current SIP of ₹{existing_sip:,.0f}/month already in place.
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

    result["agent"] = "investment_advisory"
    return result