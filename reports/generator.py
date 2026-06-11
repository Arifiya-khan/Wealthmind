"""
reports/generator.py
Formats the final WealthMind report for API response and file export.
"""

import json
import os
from datetime import datetime
from typing import Dict


def format_report(report: Dict) -> Dict:
    """Add metadata and clean up the report for API response."""
    report["generated_at"] = datetime.now().isoformat()
    report["version"] = "1.0.0"
    return report


def save_report_json(report: Dict, output_dir: str = "./reports/output") -> str:
    """Save the report as a JSON file and return the file path."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(output_dir, f"wealthmind_report_{timestamp}.json")

    with open(filepath, "w") as f:
        json.dump(report, f, indent=2)

    print(f"[Report] Saved to {filepath}")
    return filepath


def format_text_summary(report: Dict) -> str:
    """Generate a human-readable text summary of the report."""
    summary = report.get("executive_summary", {})
    budget = report.get("budget_analysis", {})
    risk = report.get("risk_assessment", {})
    invest = report.get("investment_advisory", {})
    profile = report.get("profile", {})

    lines = [
        "=" * 60,
        "          WEALTHMIND - PERSONAL FINANCE REPORT",
        "=" * 60,
        f"Generated: {report.get('generated_at', 'N/A')}",
        f"Transactions analysed: {profile.get('transactions_analysed', 0)}",
        "",
        "── FINANCIAL OVERVIEW ──────────────────────────────────",
        f"Monthly Income      : ₹{profile.get('monthly_income', 0):>10,.0f}",
        f"Total Income (3mo)  : ₹{summary.get('total_income_3_months', 0):>10,.0f}",
        f"Total Spend (3mo)   : ₹{summary.get('total_spend_3_months', 0):>10,.0f}",
        f"Net Cashflow (3mo)  : ₹{summary.get('net_cashflow_3_months', 0):>+10,.0f}",
        f"Current Balance     : ₹{profile.get('current_balance', 0):>10,.0f}",
        "",
        "── BUDGET SCORECARD ────────────────────────────────────",
        f"Budget Grade        : {summary.get('budget_grade', 'N/A')}",
        f"Budget Score        : {summary.get('budget_score', 0)}/100",
        f"Savings Rate        : {budget.get('savings_rate', 0)}%",
        f"Monthly Surplus     : ₹{budget.get('monthly_surplus_deficit', 0):>+,.0f}",
        "",
        "── RISK PROFILE ────────────────────────────────────────",
        f"Risk Level          : {summary.get('risk_profile', 'N/A')}",
        f"Risk Score          : {summary.get('risk_score', 0)}/100",
        f"Debt Burden         : {risk.get('debt_burden', {}).get('status', 'N/A')}",
        f"Emergency Fund      : {risk.get('emergency_fund', {}).get('status', 'N/A')}",
        "",
        "── INVESTMENT PROFILE ──────────────────────────────────",
        f"Investor Type       : {summary.get('investor_profile', 'N/A')}",
        f"Investable Surplus  : ₹{summary.get('investable_surplus', 0):>,.0f}/month",
        "",
        "── KEY RECOMMENDATIONS ─────────────────────────────────",
    ]

    for i, rec in enumerate(summary.get("top_recommendations", []), 1):
        lines.append(f"  {i}. {rec}")

    if summary.get("key_risks"):
        lines += ["", "── RED FLAGS ───────────────────────────────────────────"]
        for flag in summary.get("key_risks", []):
            lines.append(f"  ⚠ {flag}")

    lines.append("=" * 60)
    return "\n".join(lines)
