# 💰 WealthMind — Personal Finance AI Advisor

> A multi-agent AI system that turns raw bank statements into personalised financial reports.
> Built with LangGraph, LangChain, RAG (ChromaDB), and FastAPI.

---

## Architecture

```
Bank Statement (CSV/PDF)
        │
        ▼
┌─────────────────┐
│  FastAPI Ingest │  ← Upload endpoint
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  RAG Pipeline   │  ← ChromaDB + OpenAI Embeddings
│  (ChromaDB)     │
└────────┬────────┘
         │
         ▼
┌──────────────────────────────────────────────┐
│           LangGraph Orchestrator             │
│                                              │
│  ┌──────────────┐    ┌──────────────────┐   │
│  │ Expense      │───▶│ Budget           │   │
│  │ Parser Agent │    │ Analysis Agent   │   │
│  └──────────────┘    └────────┬─────────┘   │
│                               │             │
│  ┌──────────────┐    ┌────────▼─────────┐   │
│  │ Investment   │◀───│ Risk Assessment  │   │
│  │ Advisory     │    │ Agent            │   │
│  └──────┬───────┘    └──────────────────┘   │
│         │                                   │
│         ▼                                   │
│  ┌──────────────┐                           │
│  │ Report       │                           │
│  │ Generator    │                           │
│  └──────────────┘                           │
└──────────────────────────────────────────────┘
         │
         ▼
Personalised Financial Report (JSON + Text)
```

## Agents

| Agent | Responsibility | Output |
|---|---|---|
| **Expense Parser** | Categorise transactions, identify spend patterns, flag anomalies | Category totals, needs vs wants split |
| **Budget Analyst** | Compare actual vs 50/30/20 benchmarks, score budget | Budget grade A–F, overspending alerts |
| **Risk Assessor** | Cashflow risk, debt burden, emergency fund gap | Risk profile, red flags |
| **Investment Advisor** | Asset allocation, SIP recommendations, tax-saving (80C/80D) | Monthly investment plan |

## Tech Stack

- **Orchestration** — LangGraph (state graph with 4 agent nodes)
- **Agents** — LangChain + OpenAI GPT-4o-mini
- **RAG** — ChromaDB + OpenAI text-embedding-3-small
- **API** — FastAPI + Uvicorn
- **Ingestion** — pdfplumber (PDF) + pandas (CSV)
- **Data** — Synthetic Indian bank statement (3 months, 146 transactions)

---

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/YOUR_USERNAME/wealthmind.git
cd wealthmind
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set up environment

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 3. Run the API

```bash
uvicorn api.main:app --reload
```

Visit **http://localhost:8000/docs** for the interactive Swagger UI.

### 4. Analyse the sample data

```bash
curl -X POST http://localhost:8000/analyze/demo
```

Or upload your own CSV:

```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@data/raw/bank_statement_3months.csv" \
  -F "monthly_income=85000" \
  -F "current_balance=76518"
```

---

## Docker

```bash
docker-compose up --build
```

---

## Project Structure

```
wealthmind/
├── data/
│   └── raw/                    # Sample bank statements
├── ingestion/
│   └── parser.py               # CSV + PDF parser
├── rag/
│   └── vectorstore.py          # ChromaDB + embeddings
├── agents/
│   ├── expense_parser.py       # Agent 1
│   ├── budget_analysis.py      # Agent 2
│   ├── risk_assessment.py      # Agent 3
│   └── investment_advisory.py  # Agent 4
├── graph/
│   └── workflow.py             # LangGraph state graph
├── api/
│   └── main.py                 # FastAPI app
├── reports/
│   └── generator.py            # Report formatter
├── tests/
│   └── test_pipeline.py
├── .env.example
├── docker-compose.yml
└── requirements.txt
```

## Sample Output

```
============================================================
          WEALTHMIND - PERSONAL FINANCE REPORT
============================================================
Monthly Income      :    ₹85,000
Total Spend (3mo)   :  ₹2,23,484
Net Cashflow (3mo)  :   +₹31,518

── BUDGET SCORECARD ────────────────────────────────────
Budget Grade        : B
Budget Score        : 76/100
Savings Rate        : 12.4%

── RISK PROFILE ────────────────────────────────────────
Risk Level          : Medium
Emergency Fund      : Insufficient

── KEY RECOMMENDATIONS ─────────────────────────────────
  1. Increase SIP by ₹3,000/month to reach 20% savings rate
  2. Build emergency fund of ₹1,50,000 in liquid MF
  3. Maximise 80C limit — ₹75,000 gap remaining
```

## Sample Data

The `data/raw/` CSVs are **synthetically generated** using Faker and custom templates
to simulate a realistic Indian urban professional (Bengaluru, ₹85K/month).
No real personal data is included.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/docs` | Swagger UI |
| POST | `/analyze` | Upload statement + get full report |
| POST | `/analyze/demo` | Run on built-in sample data |

---

## Roadmap

- [ ] PDF statement support for HDFC/SBI/ICICI formats
- [ ] Multi-month trend charts
- [ ] WhatsApp / Telegram bot interface
- [ ] Goal-based planning (home, travel, retirement)
- [ ] Support for multiple accounts

---

## Disclaimer

WealthMind is a portfolio/educational project. It does not constitute SEBI-registered financial advice.
Always consult a certified financial planner before making investment decisions.
