"""
finance_engine.py — AI-Driven Financial Intelligence Engine
============================================================
Core data processing, AI categorization, analytics, anomaly detection,
forecasting, and financial advisory logic.
"""

import re
import json
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd
from pydantic import BaseModel, Field, field_validator
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ──────────────────────────────────────────────
# 1. Pydantic Models — Data Validation
# ──────────────────────────────────────────────

class ExpenseEntry(BaseModel):
    """Validates a single expense record."""
    date: datetime = Field(default_factory=datetime.now, description="Date of the expense")
    description: str = Field(..., min_length=1, max_length=500, description="Expense description")
    amount: float = Field(..., gt=0, description="Expense amount in AZN")
    category: str = Field(default="Uncategorized", description="Expense category")
    
    @field_validator("description")
    @classmethod
    def clean_description(cls, v: str) -> str:
        return v.strip()


class BudgetGoal(BaseModel):
    """Monthly budget limit."""
    month: str = Field(..., description="Month in YYYY-MM format")
    limit: float = Field(..., gt=0, description="Monthly budget limit in AZN")
    

class FinancialHealthReport(BaseModel):
    """AI-generated financial health assessment."""
    score: int = Field(..., ge=0, le=100, description="Financial health score 0-100")
    grade: str = Field(..., description="Letter grade: A, B, C, D, F")
    summary: str = Field(..., description="Brief summary of financial health")
    recommendations: list[str] = Field(default_factory=list, description="List of recommendations")


# ──────────────────────────────────────────────
# 2. AI Engine — Groq Llama 3.3 70B
# ──────────────────────────────────────────────

class AIEngine:
    """Manages all LLM interactions via LangChain + Groq."""
    
    VALID_CATEGORIES = [
        "Food & Dining", "Groceries", "Transportation", "Entertainment",
        "Shopping", "Health & Fitness", "Bills & Utilities", "Education",
        "Travel", "Subscriptions", "Personal Care", "Home & Garden",
        "Gifts & Donations", "Business", "Income", "Other"
    ]
    
    def __init__(self, api_key: str):
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=api_key,
            temperature=0.3,
            max_tokens=2048,
        )
        self.llm_streaming = ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=api_key,
            temperature=0.7,
            max_tokens=2048,
            streaming=True,
        )
    
    # ── Smart Categorization ──
    def categorize_expense(self, description: str) -> str:
        """Auto-categorize an expense description using AI."""
        categories_str = ", ".join(self.VALID_CATEGORIES)
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert expense categorizer. "
                "Given an expense description, return ONLY the most appropriate category name. "
                f"Valid categories: {categories_str}. "
                "Return ONLY the category name, nothing else. No explanation."
            )),
            ("human", "Expense: {description}")
        ])
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({"description": description}).strip()
        # Validate the returned category
        for cat in self.VALID_CATEGORIES:
            if cat.lower() in result.lower():
                return cat
        return "Other"
    
    # ── Financial Advisor (Streaming) ──
    def get_financial_advice_stream(self, spending_data: str, budget_info: str):
        """Stream AI financial advice based on spending patterns."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "Sən peşəkar maliyyə məsləhətçisisən. İstifadəçinin xərcləmə datası verilir. "
                "Azərbaycan dilində cavab ver. Tövsiyələrini konkret, praktik və fərdiləşdirilmiş şəkildə ver. "
                "Mümkün qədər rəqəmlərlə dəstəklə. Emoji istifadə et. "
                "Formatını aydın bölmələrə ayır: 📊 Analiz, 💡 Tövsiyələr, ⚠️ Xəbərdarlıqlar."
            )),
            ("human", (
                "Xərcləmə datası:\n{spending_data}\n\n"
                "Büdcə məlumatları:\n{budget_info}\n\n"
                "Zəhmət olmasa xərcləmə pattern-lərimi analiz et və maliyyə tövsiyələri ver."
            ))
        ])
        chain = prompt | self.llm_streaming | StrOutputParser()
        return chain.stream({
            "spending_data": spending_data,
            "budget_info": budget_info
        })
    
    # ── Anomaly Detection ──
    def detect_anomalies_stream(self, spending_data: str):
        """Stream anomaly detection analysis."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "Sən maliyyə anomaliyalarını aşkar edən AI ekspertisən. "
                "İstifadəçinin xərcləmə datası verilir. Azərbaycan dilində cavab ver. "
                "Aşağıdakıları aşkarla:\n"
                "1. 🔴 Qeyri-adi yüksək xərclər (ortalamadan kəskin fərqlənən)\n"
                "2. 🟡 Unudulmuş abunəliklər (təkrar ödəmələr)\n"
                "3. 🟠 Şübhəli pattern-lər\n"
                "4. ✅ Normal xərclər haqqında qısa məlumat\n"
                "Hər tapıntını rəqəmlərlə əsaslandır."
            )),
            ("human", "Xərcləmə datası:\n{spending_data}")
        ])
        chain = prompt | self.llm_streaming | StrOutputParser()
        return chain.stream({"spending_data": spending_data})
    
    # ── Financial Health Score ──
    def calculate_health_score(self, spending_data: str, budget_info: str) -> dict:
        """Calculate a financial health score using AI."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are a financial health scoring engine. "
                "Analyze the user's spending data and budget information. "
                "Return a JSON object with these exact keys:\n"
                '- "score": integer 0-100\n'
                '- "grade": one of "A+", "A", "B+", "B", "C+", "C", "D", "F"\n'
                '- "summary": one sentence in Azerbaijani\n'
                '- "recommendations": array of 3 short strings in Azerbaijani\n'
                "Return ONLY valid JSON, no markdown, no explanation."
            )),
            ("human", (
                "Spending data:\n{spending_data}\n\n"
                "Budget info:\n{budget_info}"
            ))
        ])
        chain = prompt | self.llm | StrOutputParser()
        raw = chain.invoke({
            "spending_data": spending_data,
            "budget_info": budget_info
        })
        try:
            # Try to extract JSON from possible markdown wrapping
            cleaned = raw.strip()
            if cleaned.startswith("```"):
                cleaned = re.sub(r"```(?:json)?\s*", "", cleaned)
                cleaned = cleaned.rstrip("`").strip()
            data = json.loads(cleaned)
            return {
                "score": max(0, min(100, int(data.get("score", 50)))),
                "grade": data.get("grade", "C"),
                "summary": data.get("summary", "Maliyyə vəziyyəti qiymətləndirilir."),
                "recommendations": data.get("recommendations", [])
            }
        except (json.JSONDecodeError, ValueError):
            return {
                "score": 50,
                "grade": "C",
                "summary": "Maliyyə vəziyyəti orta səviyyədədir.",
                "recommendations": ["Xərclərinizi izləməyə davam edin."]
            }
    
    # ── Forecasting ──
    def forecast_spending_stream(self, spending_data: str, days_remaining: int):
        """Stream spending forecast for the rest of the month."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "Sən maliyyə proqnozlaşdırma ekspertisən. "
                "İstifadəçinin cari aydakı xərcləmə datası verilir. "
                "Azərbaycan dilində cavab ver. Aşağıdakıları hesabla:\n"
                "1. 📈 Cari xərcləmə tempi (gündəlik ortalama)\n"
                "2. 🔮 Ayın sonuna qədər təxmini ümumi xərc\n"
                "3. 💰 Büdcə ilə müqayisə\n"
                "4. 📋 Qənaət üçün tövsiyələr\n"
                "Rəqəmləri AZN ilə göstər."
            )),
            ("human", (
                "Xərcləmə datası:\n{spending_data}\n\n"
                "Ayın sonuna qalan gün: {days_remaining}"
            ))
        ])
        chain = prompt | self.llm_streaming | StrOutputParser()
        return chain.stream({
            "spending_data": spending_data,
            "days_remaining": str(days_remaining)
        })


# ──────────────────────────────────────────────
# 3. Finance Data Engine — Analytics & Processing
# ──────────────────────────────────────────────

class FinanceDataEngine:
    """Handles all data processing, analytics, and transformations."""
    
    def __init__(self):
        self.expenses: list[dict] = []
    
    def add_expense(self, entry: ExpenseEntry) -> None:
        """Add a validated expense to the ledger."""
        self.expenses.append(entry.model_dump())
    
    def load_from_dataframe(self, df: pd.DataFrame) -> tuple[int, list[str]]:
        """
        Load expenses from a DataFrame (CSV/Excel upload).
        Returns (success_count, list_of_errors).
        """
        success = 0
        errors = []
        
        # Normalize column names
        df.columns = [c.strip().lower() for c in df.columns]
        
        for idx, row in df.iterrows():
            try:
                entry = ExpenseEntry(
                    date=pd.to_datetime(row.get("date", row.get("tarix", datetime.now()))),
                    description=str(row.get("description", row.get("açıqlama", row.get("desc", "")))),
                    amount=float(row.get("amount", row.get("məbləğ", row.get("mebleg", 0)))),
                    category=str(row.get("category", row.get("kateqoriya", "Uncategorized")))
                )
                self.expenses.append(entry.model_dump())
                success += 1
            except Exception as e:
                errors.append(f"Sətir {idx + 1}: {str(e)}")
        
        return success, errors
    
    def get_dataframe(self) -> pd.DataFrame:
        """Return all expenses as a DataFrame."""
        if not self.expenses:
            return pd.DataFrame(columns=["date", "description", "amount", "category"])
        df = pd.DataFrame(self.expenses)
        df["date"] = pd.to_datetime(df["date"])
        return df.sort_values("date", ascending=False).reset_index(drop=True)
    
    # ── Analytics ──
    
    def get_category_breakdown(self) -> pd.DataFrame:
        """Spending breakdown by category."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame(columns=["category", "total", "count", "avg"])
        grouped = df.groupby("category").agg(
            total=("amount", "sum"),
            count=("amount", "count"),
            avg=("amount", "mean")
        ).reset_index()
        return grouped.sort_values("total", ascending=False)
    
    def get_daily_spending(self) -> pd.DataFrame:
        """Daily spending trend."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame(columns=["date", "daily_total"])
        daily = df.groupby(df["date"].dt.date).agg(
            daily_total=("amount", "sum")
        ).reset_index()
        daily.columns = ["date", "daily_total"]
        return daily
    
    def get_monthly_spending(self) -> pd.DataFrame:
        """Monthly spending trend."""
        df = self.get_dataframe()
        if df.empty:
            return pd.DataFrame(columns=["month", "monthly_total"])
        df["month"] = df["date"].dt.to_period("M").astype(str)
        monthly = df.groupby("month").agg(
            monthly_total=("amount", "sum")
        ).reset_index()
        return monthly
    
    def get_current_month_total(self) -> float:
        """Total spending for the current month."""
        df = self.get_dataframe()
        if df.empty:
            return 0.0
        now = datetime.now()
        mask = (df["date"].dt.year == now.year) & (df["date"].dt.month == now.month)
        return df.loc[mask, "amount"].sum()
    
    def get_budget_status(self, budget_limit: float) -> dict:
        """Check budget status against the monthly limit."""
        current = self.get_current_month_total()
        remaining = budget_limit - current
        percentage = (current / budget_limit * 100) if budget_limit > 0 else 0
        
        if percentage >= 100:
            status = "exceeded"
            emoji = "🔴"
            message = f"Büdcənizi {current - budget_limit:.2f} AZN aşmısınız!"
        elif percentage >= 85:
            status = "critical"
            emoji = "🟠"
            message = f"Diqqət! Büdcənizin {percentage:.1f}%-i istifadə olunub."
        elif percentage >= 70:
            status = "warning"
            emoji = "🟡"
            message = f"Büdcənizin {percentage:.1f}%-i istifadə olunub."
        else:
            status = "healthy"
            emoji = "🟢"
            message = f"Büdcə vəziyyəti yaxşıdır. {percentage:.1f}% istifadə olunub."
        
        return {
            "current": current,
            "limit": budget_limit,
            "remaining": remaining,
            "percentage": percentage,
            "status": status,
            "emoji": emoji,
            "message": message
        }
    
    def get_spending_summary_text(self) -> str:
        """Generate a text summary of spending for AI consumption."""
        df = self.get_dataframe()
        if df.empty:
            return "Heç bir xərc datası yoxdur."
        
        lines = [f"Ümumi xərc sayı: {len(df)}", f"Ümumi məbləğ: {df['amount'].sum():.2f} AZN"]
        
        cat_breakdown = self.get_category_breakdown()
        lines.append("\nKateqoriya üzrə xərclər:")
        for _, row in cat_breakdown.iterrows():
            lines.append(f"  - {row['category']}: {row['total']:.2f} AZN ({row['count']} əməliyyat)")
        
        lines.append(f"\nOrta xərc: {df['amount'].mean():.2f} AZN")
        lines.append(f"Ən böyük xərc: {df['amount'].max():.2f} AZN — {df.loc[df['amount'].idxmax(), 'description']}")
        lines.append(f"Ən kiçik xərc: {df['amount'].min():.2f} AZN — {df.loc[df['amount'].idxmin(), 'description']}")
        
        # Date range
        lines.append(f"\nTarix aralığı: {df['date'].min().strftime('%Y-%m-%d')} — {df['date'].max().strftime('%Y-%m-%d')}")
        
        return "\n".join(lines)
    
    def get_days_remaining_in_month(self) -> int:
        """Days remaining in the current month."""
        now = datetime.now()
        if now.month == 12:
            next_month = datetime(now.year + 1, 1, 1)
        else:
            next_month = datetime(now.year, now.month + 1, 1)
        return (next_month - now).days
    
    def get_stats(self) -> dict:
        """Quick stats for the dashboard."""
        df = self.get_dataframe()
        if df.empty:
            return {
                "total_expenses": 0,
                "total_amount": 0.0,
                "avg_amount": 0.0,
                "max_amount": 0.0,
                "categories_count": 0,
                "this_month": 0.0,
            }
        return {
            "total_expenses": len(df),
            "total_amount": df["amount"].sum(),
            "avg_amount": df["amount"].mean(),
            "max_amount": df["amount"].max(),
            "categories_count": df["category"].nunique(),
            "this_month": self.get_current_month_total(),
        }
