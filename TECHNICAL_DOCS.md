# 📄 Technical Documentation — AI-Driven Personal Finance Tracker

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    app.py (Streamlit UI)                 │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │Dashboard │ │AI Advisor│ │ Anomaly  │ │  Forecast  │ │
│  │  Tab     │ │   Tab    │ │Detection │ │    Tab     │ │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └─────┬──────┘ │
│       │             │            │              │        │
│  ┌────▼─────────────▼────────────▼──────────────▼──────┐ │
│  │              finance_engine.py                      │ │
│  │  ┌───────────────┐  ┌─────────────────────────┐     │ │
│  │  │FinanceDataEng │  │  AIEngine (Groq/Llama)  │     │ │
│  │  │  - Analytics  │  │  - Categorization       │     │ │
│  │  │  - Budget     │  │  - Advisory (streaming) │     │ │
│  │  │  - Stats      │  │  - Anomaly Detection    │     │ │
│  │  │  - Transforms │  │  - Health Score         │     │ │
│  │  └───────────────┘  │  - Forecasting          │     │ │
│  │                     └─────────────────────────┘     │ │
│  │  ┌─────────────────────────────┐                    │ │
│  │  │  Pydantic Models            │                    │ │
│  │  │  - ExpenseEntry             │                    │ │
│  │  │  - BudgetGoal               │                    │ │
│  │  │  - FinancialHealthReport    │                    │ │
│  │  └─────────────────────────────┘                    │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## 🔧 Module Breakdown

### `finance_engine.py`

| Component | Purpose |
|-----------|---------|
| `ExpenseEntry` | Pydantic model — validates date, description, amount, category |
| `BudgetGoal` | Pydantic model — month + limit validation |
| `FinancialHealthReport` | Pydantic model — score, grade, summary, recommendations |
| `AIEngine` | LangChain + Groq LLM integration for all AI features |
| `FinanceDataEngine` | Pandas-based data processing, analytics, budget tracking |

### `app.py`

| Section | Purpose |
|---------|---------|
| Sidebar | API key config, expense input form, CSV/Excel upload, budget limit |
| Dashboard Tab | Plotly pie chart (categories), line chart (daily trend), budget bar, health score |
| AI Advisor Tab | Streaming financial advice based on spending patterns |
| Anomaly Tab | AI-powered detection of suspicious/unusual spending |
| Forecast Tab | End-of-month spending prediction |
| Transactions Tab | Filterable/sortable expense table with CSV export |

## 🤖 AI Logic Flow

### Smart Categorization
```
User Input ("Wolt 15 AZN")
    → LangChain ChatPromptTemplate (system + human)
    → Groq Llama 3.3 70B (temperature=0.3 for consistency)
    → StrOutputParser → Validated against VALID_CATEGORIES
    → Returns: "Food & Dining"
```

### Financial Health Score
```
Spending Summary Text + Budget Info
    → LLM prompt requesting JSON output
    → Parse JSON: {score, grade, summary, recommendations}
    → Fallback to defaults on parse failure
    → Display with color-coded UI
```

### Streaming Responses (Advisor / Anomaly / Forecast)
```
Data → ChatPromptTemplate → llm_streaming (streaming=True)
    → StrOutputParser → chain.stream()
    → Real-time token-by-token display in Streamlit
```

## 📊 Data Validation (Pydantic)

All expense data passes through `ExpenseEntry`:
- **date**: Auto-defaults to `datetime.now()` if not provided
- **description**: 1-500 chars, auto-stripped
- **amount**: Must be > 0
- **category**: Defaults to "Uncategorized", AI assigns if available

CSV/Excel uploads are row-validated with error collection — partial imports succeed.

## 🚀 Running the Application

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set your Groq API key in the sidebar after launch.
Get a free key at: https://console.groq.com
