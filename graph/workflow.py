"""
graph/workflow.py
LangGraph state graph that orchestrates all 4 agents end-to-end.
"""

from typing import Dict, List, TypedDict, Optional
from langgraph.graph import StateGraph, END

from agents.expense_parser import run_expense_parser
from agents.budget_analysis import run_budget_analysis
from agents.risk_assessment import run_risk_assessment
from agents.investment_advisory import run_investment_advisory


# ── State schema ──────────────────────────────────────────────────────────────

class FinanceState(TypedDict):
    # Input
    transactions: List[Dict]
    monthly_income: float
    current_balance: float

    # Agent outputs (filled progressively)
    expense_data: Optional[Dict]
    budget_data: Optional[Dict]
    risk_data: Optional[Dict]
    investment_data: Optional[Dict]

    # Final
    report: Optional[Dict]
    error: Optional[str]


# ── Node functions ─────────────────────────────────────────────────────────────

def expense_parser_node(state: FinanceState) -> FinanceState:
    print("[Graph] Running Expense Parser Agent...")
    try:
        result = run_expense_parser(state["transactions"])
        return {**state, "expense_data": result}
    except Exception as e:
        return {**state, "error": f"Expense parser failed: {str(e)}"}


def budget_analysis_node(state: FinanceState) -> FinanceState:
    print("[Graph] Running Budget Analysis Agent...")
    if state.get("error"):
        return state
    try:
        result = run_budget_analysis(
            expense_data=state["expense_data"],
            monthly_income=state["monthly_income"],
        )
        return {**state, "budget_data": result}
    except Exception as e:
        return {**state, "error": f"Budget analysis failed: {str(e)}"}


def risk_assessment_node(state: FinanceState) -> FinanceState:
    print("[Graph] Running Risk Assessment Agent...")
    if state.get("error"):
        return state
    try:
        result = run_risk_assessment(
            budget_data=state["budget_data"],
            expense_data=state["expense_data"],
            current_balance=state["current_balance"],
        )
        return {**state, "risk_data": result}
    except Exception as e:
        return {**state, "error": f"Risk assessment failed: {str(e)}"}


def investment_advisory_node(state: FinanceState) -> FinanceState:
    print("[Graph] Running Investment Advisory Agent...")
    if state.get("error"):
        return state
    try:
        result = run_investment_advisory(
            risk_data=state["risk_data"],
            budget_data=state["budget_data"],
            expense_data=state["expense_data"],
        )
        return {**state, "investment_data": result}
    except Exception as e:
        return {**state, "error": f"Investment advisory failed: {str(e)}"}


def report_generator_node(state: FinanceState) -> FinanceState:
    print("[Graph] Generating Final Report...")
    if state.get("error"):
        return {**state, "report": {"error": state["error"]}}

    report = {
        "status": "success",
        "profile": {
            "monthly_income": state["monthly_income"],
            "current_balance": state["current_balance"],
            "transactions_analysed": len(state["transactions"]),
        },
        "expense_analysis": state.get("expense_data", {}),
        "budget_analysis": state.get("budget_data", {}),
        "risk_assessment": state.get("risk_data", {}),
        "investment_advisory": state.get("investment_data", {}),
        "executive_summary": _build_executive_summary(state),
    }
    return {**state, "report": report}


def _build_executive_summary(state: FinanceState) -> Dict:
    expense = state.get("expense_data", {})
    budget = state.get("budget_data", {})
    risk = state.get("risk_data", {})
    invest = state.get("investment_data", {})

    return {
        "total_spend_3_months": expense.get("total_spend", 0),
        "total_income_3_months": expense.get("total_income", 0),
        "net_cashflow_3_months": expense.get("net_cashflow", 0),
        "budget_grade": budget.get("budget_grade", "N/A"),
        "budget_score": budget.get("budget_score", 0),
        "risk_profile": risk.get("risk_profile", "N/A"),
        "risk_score": risk.get("overall_risk_score", 0),
        "investor_profile": invest.get("investor_profile", "N/A"),
        "investable_surplus": invest.get("investable_surplus", 0),
        "top_recommendations": invest.get("immediate_actions", []),
        "key_risks": risk.get("red_flags", []),
    }


# ── Build the graph ────────────────────────────────────────────────────────────

def build_workflow() -> StateGraph:
    graph = StateGraph(FinanceState)

    graph.add_node("expense_parser", expense_parser_node)
    graph.add_node("budget_analysis", budget_analysis_node)
    graph.add_node("risk_assessment", risk_assessment_node)
    graph.add_node("investment_advisory", investment_advisory_node)
    graph.add_node("report_generator", report_generator_node)

    graph.set_entry_point("expense_parser")
    graph.add_edge("expense_parser", "budget_analysis")
    graph.add_edge("budget_analysis", "risk_assessment")
    graph.add_edge("risk_assessment", "investment_advisory")
    graph.add_edge("investment_advisory", "report_generator")
    graph.add_edge("report_generator", END)

    return graph.compile()


# Compiled workflow (import this)
workflow = build_workflow()
