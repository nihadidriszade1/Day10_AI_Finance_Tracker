"""
app.py — AI-Driven Personal Finance Tracker
=============================================
Streamlit UI with smart categorization, analytics dashboard,
AI financial advisor, budget goals, anomaly detection & forecasting.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from finance_engine import AIEngine, FinanceDataEngine, ExpenseEntry

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="💰 AI Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────
# Custom CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* Global */
.stApp {
    font-family: 'Inter', sans-serif;
}

/* Hero card */
.hero-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem 2.5rem;
    border-radius: 20px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 20px 60px rgba(102, 126, 234, 0.3);
}
.hero-card h1 {
    font-size: 2rem;
    font-weight: 800;
    margin: 0 0 0.3rem 0;
}
.hero-card p {
    opacity: 0.9;
    font-size: 1rem;
    margin: 0;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(145deg, #1e1e2e, #2a2a3e);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(102, 126, 234, 0.2);
}
.metric-value {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea, #764ba2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.metric-label {
    font-size: 0.85rem;
    color: #888;
    margin-top: 0.3rem;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* Health score */
.health-score-container {
    background: linear-gradient(145deg, #1a1a2e, #16213e);
    border-radius: 20px;
    padding: 2rem;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.05);
    box-shadow: 0 15px 50px rgba(0,0,0,0.3);
}
.health-score {
    font-size: 4.5rem;
    font-weight: 800;
    margin: 0.5rem 0;
}
.health-grade {
    font-size: 1.5rem;
    font-weight: 700;
    padding: 0.3rem 1.2rem;
    border-radius: 30px;
    display: inline-block;
    margin: 0.5rem 0;
}

/* Budget bar */
.budget-bar-bg {
    background: rgba(255,255,255,0.1);
    border-radius: 12px;
    height: 24px;
    overflow: hidden;
    margin: 0.5rem 0;
}
.budget-bar-fill {
    height: 100%;
    border-radius: 12px;
    transition: width 1s ease;
    background: linear-gradient(90deg, #00d2ff, #3a7bd5);
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0c29, #302b63, #24243e);
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e0e0ff;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
}

/* Expander */
.streamlit-expanderHeader {
    font-weight: 600;
    font-size: 1rem;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Session State Init
# ──────────────────────────────────────────────
if "engine" not in st.session_state:
    st.session_state.engine = FinanceDataEngine()
if "ai_engine" not in st.session_state:
    st.session_state.ai_engine = None
if "budget_limit" not in st.session_state:
    st.session_state.budget_limit = 0.0
if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False

engine: FinanceDataEngine = st.session_state.engine


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔑 API Konfiqurasiya")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="https://console.groq.com adresindən əldə edin"
    )
    if api_key:
        st.session_state.ai_engine = AIEngine(api_key)
        st.session_state.api_key_set = True
        st.success("✅ AI Engine aktivdir")
    
    st.markdown("---")
    
    # ── Add Expense ──
    st.markdown("## ➕ Xərc Əlavə Et")
    with st.form("add_expense_form", clear_on_submit=True):
        exp_desc = st.text_input("Açıqlama", placeholder="Məs: Wolt 15 AZN")
        col_a, col_b = st.columns(2)
        with col_a:
            exp_amount = st.number_input("Məbləğ (AZN)", min_value=0.01, value=10.0, step=0.5)
        with col_b:
            exp_date = st.date_input("Tarix", value=datetime.now())
        
        # Manual category override
        manual_cat = st.selectbox(
            "Kateqoriya (boş = AI təyin edəcək)",
            ["AI ilə avtomatik"] + AIEngine.VALID_CATEGORIES
        )
        submitted = st.form_submit_button("💾 Əlavə Et", use_container_width=True)
        
        if submitted and exp_desc:
            category = manual_cat
            if category == "AI ilə avtomatik":
                if st.session_state.ai_engine:
                    with st.spinner("🤖 AI kateqoriya təyin edir..."):
                        category = st.session_state.ai_engine.categorize_expense(exp_desc)
                else:
                    category = "Other"
            
            try:
                entry = ExpenseEntry(
                    date=datetime.combine(exp_date, datetime.min.time()),
                    description=exp_desc,
                    amount=exp_amount,
                    category=category
                )
                engine.add_expense(entry)
                st.success(f"✅ '{exp_desc}' → **{category}** ({exp_amount} AZN)")
                st.rerun()
            except Exception as e:
                st.error(f"Xəta: {e}")
    
    st.markdown("---")
    
    # ── Upload CSV/Excel ──
    st.markdown("## 📂 Data Yüklə")
    uploaded = st.file_uploader(
        "CSV və ya Excel faylı yükləyin",
        type=["csv", "xlsx", "xls"],
        help="Sütunlar: date, description, amount, category"
    )
    if uploaded:
        try:
            if uploaded.name.endswith(".csv"):
                df_upload = pd.read_csv(uploaded)
            else:
                df_upload = pd.read_excel(uploaded)
            
            success, errors = engine.load_from_dataframe(df_upload)
            st.success(f"✅ {success} xərc yükləndi")
            if errors:
                with st.expander(f"⚠️ {len(errors)} xəta"):
                    for err in errors:
                        st.caption(err)
            st.rerun()
        except Exception as e:
            st.error(f"Fayl oxunarkən xəta: {e}")
    
    st.markdown("---")
    
    # ── Budget Goal ──
    st.markdown("## 🎯 Aylıq Büdcə Limiti")
    budget = st.number_input(
        "Limit (AZN)", min_value=0.0, value=st.session_state.budget_limit,
        step=50.0, key="budget_input"
    )
    if budget != st.session_state.budget_limit:
        st.session_state.budget_limit = budget
    
    st.markdown("---")
    st.caption("Built with ❤️ using Streamlit + Groq AI")


# ──────────────────────────────────────────────
# Main Content
# ──────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero-card">
    <h1>💰 AI Finance Tracker</h1>
    <p>Süni zəka ilə gücləndirilmiş şəxsi maliyyə idarəetmə sistemi</p>
</div>
""", unsafe_allow_html=True)

stats = engine.get_stats()

# ── Metric Cards Row ──
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{stats['total_amount']:.0f}</div>
        <div class="metric-label">Ümumi Xərc (AZN)</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{stats['total_expenses']}</div>
        <div class="metric-label">Əməliyyat Sayı</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{stats['avg_amount']:.1f}</div>
        <div class="metric-label">Orta Xərc (AZN)</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{stats['categories_count']}</div>
        <div class="metric-label">Kateqoriya</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Dashboard",
    "🤖 AI Məsləhətçi",
    "🔍 Anomaliya Aşkarı",
    "🔮 Proqnoz",
    "📋 Əməliyyatlar"
])


# ━━━━━━━━━━━ TAB 1: Dashboard ━━━━━━━━━━━
with tab1:
    if stats["total_expenses"] == 0:
        st.info("📝 Hələ heç bir xərc əlavə olunmayıb. Sidebar-dan xərc əlavə edin və ya CSV/Excel faylı yükləyin.")
    else:
        # Budget status
        if st.session_state.budget_limit > 0:
            bs = engine.get_budget_status(st.session_state.budget_limit)
            
            # Color for bar
            bar_color = {
                "healthy": "#00d2ff",
                "warning": "#ffc107",
                "critical": "#ff6b35",
                "exceeded": "#ff1744"
            }.get(bs["status"], "#00d2ff")
            
            pct_display = min(bs["percentage"], 100)
            
            st.markdown(f"""
            <div style="background: linear-gradient(145deg, #1a1a2e, #16213e); border-radius: 16px; padding: 1.5rem; margin-bottom: 1.5rem; border: 1px solid rgba(255,255,255,0.05);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <span style="font-size: 1.1rem; font-weight: 600;">{bs['emoji']} Aylıq Büdcə</span>
                    <span style="font-weight: 700; color: {bar_color};">{bs['current']:.0f} / {bs['limit']:.0f} AZN</span>
                </div>
                <div class="budget-bar-bg">
                    <div class="budget-bar-fill" style="width: {pct_display}%; background: {bar_color};"></div>
                </div>
                <p style="margin: 0.5rem 0 0; font-size: 0.9rem; opacity: 0.8;">{bs['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Charts row
        left_col, right_col = st.columns(2)
        
        with left_col:
            st.markdown("#### 🥧 Kateqoriya üzrə Xərclər")
            cat_df = engine.get_category_breakdown()
            if not cat_df.empty:
                fig_pie = px.pie(
                    cat_df, values="total", names="category",
                    color_discrete_sequence=px.colors.qualitative.Set3,
                    hole=0.45
                )
                fig_pie.update_traces(
                    textposition="inside", textinfo="percent+label",
                    hovertemplate="<b>%{label}</b><br>Məbləğ: %{value:.2f} AZN<br>Pay: %{percent}<extra></extra>"
                )
                fig_pie.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter", color="#ccc"),
                    showlegend=False,
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=380
                )
                st.plotly_chart(fig_pie, use_container_width=True)
        
        with right_col:
            st.markdown("#### 📈 Gündəlik Xərcləmə Trendi")
            daily_df = engine.get_daily_spending()
            if not daily_df.empty:
                fig_line = go.Figure()
                fig_line.add_trace(go.Scatter(
                    x=daily_df["date"], y=daily_df["daily_total"],
                    mode="lines+markers",
                    fill="tozeroy",
                    line=dict(color="#667eea", width=3, shape="spline"),
                    marker=dict(size=8, color="#764ba2"),
                    fillcolor="rgba(102,126,234,0.15)",
                    hovertemplate="<b>%{x}</b><br>Xərc: %{y:.2f} AZN<extra></extra>"
                ))
                fig_line.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="Inter", color="#ccc"),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.05)", title="AZN"),
                    margin=dict(t=20, b=20, l=20, r=20),
                    height=380
                )
                st.plotly_chart(fig_line, use_container_width=True)
        
        # Financial Health Score
        if st.session_state.api_key_set and st.session_state.ai_engine:
            st.markdown("---")
            st.markdown("### 🏥 Financial Health Score")
            
            if st.button("🔄 Maliyyə Sağlamlığını Hesabla", key="calc_health"):
                with st.spinner("🤖 AI maliyyə sağlamlığınızı analiz edir..."):
                    budget_info = f"Aylıq limit: {st.session_state.budget_limit} AZN" if st.session_state.budget_limit > 0 else "Limit təyin olunmayıb"
                    health = st.session_state.ai_engine.calculate_health_score(
                        engine.get_spending_summary_text(), budget_info
                    )
                    st.session_state.health_data = health
            
            if "health_data" in st.session_state:
                h = st.session_state.health_data
                score = h["score"]
                
                # Score color
                if score >= 80:
                    s_color = "#00e676"
                elif score >= 60:
                    s_color = "#ffc107"
                elif score >= 40:
                    s_color = "#ff9800"
                else:
                    s_color = "#ff1744"
                
                h_left, h_right = st.columns([1, 2])
                with h_left:
                    st.markdown(f"""
                    <div class="health-score-container">
                        <div style="font-size: 0.9rem; opacity: 0.7; text-transform: uppercase; letter-spacing: 2px;">Maliyyə Sağlamlığı</div>
                        <div class="health-score" style="color: {s_color};">{score}</div>
                        <div class="health-grade" style="background: {s_color}22; color: {s_color}; border: 2px solid {s_color};">{h['grade']}</div>
                        <p style="margin-top: 1rem; font-size: 0.95rem; opacity: 0.85;">{h['summary']}</p>
                    </div>
                    """, unsafe_allow_html=True)
                with h_right:
                    st.markdown("#### 💡 Tövsiyələr")
                    for i, rec in enumerate(h.get("recommendations", []), 1):
                        st.info(f"**{i}.** {rec}")


# ━━━━━━━━━━━ TAB 2: AI Advisor ━━━━━━━━━━━
with tab2:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Sidebar-dan Groq API Key daxil edin.")
    elif stats["total_expenses"] == 0:
        st.info("📝 Hələ xərc datası yoxdur.")
    else:
        st.markdown("### 🤖 AI Maliyyə Məsləhətçisi")
        st.caption("Xərcləmə pattern-lərinizi analiz edib fərdiləşdirilmiş tövsiyələr verir.")
        
        if st.button("💬 Tövsiyə Al", key="get_advice", use_container_width=True):
            budget_info = f"Aylıq büdcə limiti: {st.session_state.budget_limit} AZN" if st.session_state.budget_limit > 0 else "Büdcə limiti təyin olunmayıb"
            spending_text = engine.get_spending_summary_text()
            
            with st.container():
                st.markdown("---")
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.get_financial_advice_stream(spending_text, budget_info):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.markdown(full_response)


# ━━━━━━━━━━━ TAB 3: Anomaly Detection ━━━━━━━━━━━
with tab3:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Sidebar-dan Groq API Key daxil edin.")
    elif stats["total_expenses"] == 0:
        st.info("📝 Hələ xərc datası yoxdur.")
    else:
        st.markdown("### 🔍 Anomaliya Aşkarlanması")
        st.caption("Şübhəli xərclər, unudulmuş abunəliklər və gözlənilməz pattern-ləri aşkarlayır.")
        
        if st.button("🔎 Anomaliyaları Tap", key="detect_anomalies", use_container_width=True):
            spending_text = engine.get_spending_summary_text()
            
            # Also include raw recent data for better analysis
            df_recent = engine.get_dataframe().head(50)
            raw_data = "\n\nSon əməliyyatlar:\n"
            for _, row in df_recent.iterrows():
                raw_data += f"  {row['date'].strftime('%Y-%m-%d')} | {row['description']} | {row['amount']:.2f} AZN | {row['category']}\n"
            
            with st.container():
                st.markdown("---")
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.detect_anomalies_stream(spending_text + raw_data):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.markdown(full_response)


# ━━━━━━━━━━━ TAB 4: Forecasting ━━━━━━━━━━━
with tab4:
    if not st.session_state.api_key_set:
        st.warning("⚠️ Sidebar-dan Groq API Key daxil edin.")
    elif stats["total_expenses"] == 0:
        st.info("📝 Hələ xərc datası yoxdur.")
    else:
        st.markdown("### 🔮 Xərcləmə Proqnozu")
        st.caption("Mövcud trendə əsasən ayın sonuna qədər xərcləmə proqnozu verir.")
        
        days_left = engine.get_days_remaining_in_month()
        st.markdown(f"📅 Ayın sonuna **{days_left} gün** qalıb.")
        
        if st.button("🔮 Proqnoz Hesabla", key="forecast", use_container_width=True):
            spending_text = engine.get_spending_summary_text()
            
            with st.container():
                st.markdown("---")
                response_area = st.empty()
                full_response = ""
                for chunk in st.session_state.ai_engine.forecast_spending_stream(spending_text, days_left):
                    full_response += chunk
                    response_area.markdown(full_response + "▌")
                response_area.markdown(full_response)


# ━━━━━━━━━━━ TAB 5: Transactions ━━━━━━━━━━━
with tab5:
    st.markdown("### 📋 Bütün Əməliyyatlar")
    df = engine.get_dataframe()
    
    if df.empty:
        st.info("📝 Hələ heç bir xərc əlavə olunmayıb.")
    else:
        # Filters
        f1, f2 = st.columns(2)
        with f1:
            cats = ["Hamısı"] + sorted(df["category"].unique().tolist())
            sel_cat = st.selectbox("Kateqoriya Filteri", cats)
        with f2:
            sort_opt = st.selectbox("Sıralama", ["Tarix (yeni→köhnə)", "Tarix (köhnə→yeni)", "Məbləğ (böyük→kiçik)", "Məbləğ (kiçik→böyük)"])
        
        filtered = df.copy()
        if sel_cat != "Hamısı":
            filtered = filtered[filtered["category"] == sel_cat]
        
        if sort_opt == "Tarix (köhnə→yeni)":
            filtered = filtered.sort_values("date", ascending=True)
        elif sort_opt == "Məbləğ (böyük→kiçik)":
            filtered = filtered.sort_values("amount", ascending=False)
        elif sort_opt == "Məbləğ (kiçik→böyük)":
            filtered = filtered.sort_values("amount", ascending=True)
        
        # Display
        display_df = filtered.copy()
        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
        display_df.columns = ["Tarix", "Açıqlama", "Məbləğ (AZN)", "Kateqoriya"]
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Məbləğ (AZN)": st.column_config.NumberColumn(format="%.2f AZN")
            }
        )
        
        st.caption(f"Göstərilən: {len(filtered)} əməliyyat | Ümumi: {filtered['amount'].sum():.2f} AZN")
        
        # Download
        csv_data = display_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 CSV olaraq yüklə", csv_data,
            "finance_data.csv", "text/csv",
            use_container_width=True
        )
