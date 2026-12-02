import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Account Takeover Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Design tokens
# ----------------------------------------------------------------------------
BG = "#0A0E17"
PANEL = "#11171F"
CARD = "#141B26"
BORDER = "#222B38"
TEXT = "#E7ECF3"
TEXT_DIM = "#8993A6"
TEXT_FAINT = "#5B6576"

LOW = "#2DD9B9"      # low risk tier
MED = "#F2A93C"      # medium risk tier
HIGH = "#EF4A5E"      # high risk tier
BLUE = "#4C8DFF"      # neutral / model accent

RISK_COLORS = {"Low": LOW, "Medium": MED, "High": HIGH}

# ----------------------------------------------------------------------------
# Global styling
# ----------------------------------------------------------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap');

#MainMenu, footer, header {{visibility: hidden;}}

html, body, .stApp {{
    background-color: {BG} !important;
    color: {TEXT};
    font-family: 'Inter', sans-serif;
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}}

section[data-testid="stSidebar"] {{
    background-color: {PANEL};
    border-right: 1px solid {BORDER};
}}

/* ---- Hero header ---- */
.hero {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1px solid {BORDER};
    padding-bottom: 18px;
    margin-bottom: 28px;
}}
.hero-title {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 2.0rem;
    color: {TEXT};
    margin: 0;
    letter-spacing: -0.02em;
}}
.hero-sub {{
    color: {TEXT_DIM};
    font-size: 0.92rem;
    margin-top: 4px;
}}
.status-pill {{
    display: flex;
    align-items: center;
    gap: 8px;
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 100px;
    padding: 7px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: {TEXT_DIM};
    white-space: nowrap;
}}
.dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: {LOW};
    box-shadow: 0 0 0 0 rgba(45, 217, 185, 0.6);
    animation: pulse 2s infinite;
}}
@keyframes pulse {{
    0% {{ box-shadow: 0 0 0 0 rgba(45, 217, 185, 0.5); }}
    70% {{ box-shadow: 0 0 0 6px rgba(45, 217, 185, 0); }}
    100% {{ box-shadow: 0 0 0 0 rgba(45, 217, 185, 0); }}
}}

/* ---- Section eyebrow ---- */
.eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: {BLUE};
    margin-bottom: 2px;
}}
.section-title {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 1.25rem;
    color: {TEXT};
    margin-top: 0;
    margin-bottom: 16px;
}}

/* ---- KPI cards ---- */
.kpi-card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-radius: 10px;
    padding: 18px 18px 16px 18px;
    height: 100%;
}}
.kpi-label {{
    color: {TEXT_DIM};
    font-size: 0.78rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}}
.kpi-value {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.05rem;
    font-weight: 700;
    color: {TEXT};
    margin-top: 6px;
    line-height: 1.1;
}}
.kpi-desc {{
    color: {TEXT_FAINT};
    font-size: 0.78rem;
    margin-top: 8px;
    line-height: 1.35;
}}
.kpi-bar {{
    height: 3px;
    border-radius: 3px;
    margin-top: 12px;
}}

/* ---- Mini stat cards (tier counts) ---- */
.tier-card {{
    background: {CARD};
    border: 1px solid {BORDER};
    border-left: 3px solid var(--tier-color);
    border-radius: 8px;
    padding: 14px 16px;
    margin-bottom: 10px;
}}
.tier-name {{
    font-size: 0.82rem;
    color: {TEXT_DIM};
    display: flex;
    align-items: center;
    gap: 8px;
}}
.tier-swatch {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--tier-color);
}}
.tier-value {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.3rem;
    font-weight: 600;
    color: {TEXT};
    margin-top: 4px;
}}

/* ---- Footer status bar ---- */
.footer-bar {{
    margin-top: 36px;
    border-top: 1px solid {BORDER};
    padding-top: 18px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    color: {TEXT_FAINT};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
}}
.footer-ok {{
    color: {LOW};
}}

hr.divider {{
    border: none;
    border-top: 1px solid {BORDER};
    margin: 30px 0;
}}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
risk_data = pd.DataFrame({
    "Risk Level": ["Low", "Medium", "High"],
    "Count": [42141, 35771, 22088],
})

fraud_data = pd.DataFrame({
    "Risk Level": ["Low", "Medium", "High"],
    "Fraud": [31, 283, 1384],
})

combined = risk_data.merge(fraud_data, on="Risk Level")
combined["Fraud Rate"] = (combined["Fraud"] / combined["Count"] * 100).round(2)

feature_data = pd.DataFrame({
    "Feature": [
        "velocity_1h", "ip_risk_score", "amount", "amount_vs_avg_ratio",
        "credit_limit", "device_known", "account_age_days",
        "time_since_last_s", "hour_of_day", "day_of_week",
    ],
    "Importance": [0.283, 0.173, 0.105, 0.073, 0.045, 0.044, 0.044, 0.042, 0.033, 0.021],
}).sort_values("Importance", ascending=True)

TOTAL_ACCOUNTS = int(risk_data["Count"].sum())
TOTAL_FRAUD = int(fraud_data["Fraud"].sum())
OVERALL_RATE = round(TOTAL_FRAUD / TOTAL_ACCOUNTS * 100, 2)

# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🛡️ Project Overview")
    st.markdown(
        f"<span style='color:{TEXT_DIM};font-size:0.85rem'>"
        "A Random Forest classifier flags accounts likely to be hijacked. "
        "Predictions feed a User Behavior Analytics (UBA) layer that buckets "
        "every account into a Low / Medium / High risk tier for review."
        "</span>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr class='divider' style='margin:16px 0;'>", unsafe_allow_html=True)

    st.markdown(f"<span class='eyebrow'>Dataset Snapshot</span>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div style='font-family:JetBrains Mono, monospace; font-size:0.85rem; color:{TEXT}; line-height:1.9;'>
        Accounts monitored &nbsp;<b>{TOTAL_ACCOUNTS:,}</b><br>
        Confirmed fraud &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>{TOTAL_FRAUD:,}</b><br>
        Overall fraud rate &nbsp;<b>{OVERALL_RATE}%</b>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<hr class='divider' style='margin:16px 0;'>", unsafe_allow_html=True)
    st.markdown(f"<span class='eyebrow'>Risk Tier Legend</span>", unsafe_allow_html=True)
    for tier, color in RISK_COLORS.items():
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:8px;margin:6px 0;font-size:0.85rem;color:{TEXT_DIM}'>"
            f"<span style='width:9px;height:9px;border-radius:50%;background:{color};display:inline-block'></span>{tier} risk</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<hr class='divider' style='margin:16px 0;'>", unsafe_allow_html=True)
    st.caption("Model: Random Forest · v1.0")

# ----------------------------------------------------------------------------
# Hero header
# ----------------------------------------------------------------------------
st.markdown(f"""
<div class="hero">
    <div>
        <p class="hero-title">Account Takeover Detection</p>
        <p class="hero-sub">Random Forest classifier + UBA risk scoring · production monitoring</p>
    </div>
    <div class="status-pill">
        <span class="dot"></span> LIVE · updated {datetime.now().strftime('%b %d, %Y · %H:%M')}
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# KPI section — model performance
# ----------------------------------------------------------------------------
st.markdown("<span class='eyebrow'>Model Performance</span>", unsafe_allow_html=True)
st.markdown("<p class='section-title'>Random Forest Classifier</p>", unsafe_allow_html=True)

kpis = [
    ("Accuracy", "99.14%", "Correct on 991 of every 1,000 predictions", BLUE),
    ("Precision", "94.21%", "Of accounts flagged as takeovers, 94% truly were", LOW),
    ("Recall", "52.65%", "Catches just over half of all real takeover attempts", MED),
    ("F1 Score", "67.55%", "Harmonic balance of precision and recall", BLUE),
]

cols = st.columns(4)
for col, (label, value, desc, color) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-desc">{desc}</div>
            <div class="kpi-bar" style="background:{color}; opacity:0.85;"></div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<hr class='divider'>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Risk tier breakdown
# ----------------------------------------------------------------------------
st.markdown("<span class='eyebrow'>User Behavior Analytics</span>", unsafe_allow_html=True)
st.markdown("<p class='section-title'>Risk Tier Breakdown</p>", unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

def styled_bar(df, x_col, y_col, value_fmt, title):
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x_col],
        y=df[y_col],
        marker_color=[RISK_COLORS[r] for r in df[x_col]],
        text=[value_fmt(v) for v in df[y_col]],
        textposition="outside",
        textfont=dict(family="JetBrains Mono, monospace", size=12, color=TEXT),
        hovertemplate="%{x}: " + "%{text}<extra></extra>",
        width=0.55,
    ))
    fig.update_layout(
        title=dict(text=title, font=dict(family="Inter", size=13, color=TEXT_DIM)),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=TEXT_DIM),
        margin=dict(l=10, r=10, t=40, b=10),
        height=300,
        xaxis=dict(showgrid=False, color=TEXT_DIM),
        yaxis=dict(showgrid=True, gridcolor=BORDER, color=TEXT_DIM, zeroline=False),
        showlegend=False,
    )
    return fig

with c1:
    fig = styled_bar(combined, "Risk Level", "Count", lambda v: f"{v:,}", "Accounts monitored")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with c2:
    fig = styled_bar(combined, "Risk Level", "Fraud", lambda v: f"{v:,}", "Confirmed fraud cases")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with c3:
    fig = styled_bar(combined, "Risk Level", "Fraud Rate", lambda v: f"{v}%", "Fraud rate within tier")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.markdown(
    f"<p style='color:{TEXT_FAINT}; font-size:0.82rem; margin-top:-6px;'>"
    f"High-risk accounts make up {combined.loc[combined['Risk Level']=='High','Count'].values[0]/TOTAL_ACCOUNTS*100:.0f}% "
    f"of volume but account for {combined.loc[combined['Risk Level']=='High','Fraud'].values[0]/TOTAL_FRAUD*100:.0f}% "
    f"of confirmed fraud — the UBA tiering concentrates review effort where it matters."
    "</p>",
    unsafe_allow_html=True,
)

st.markdown("<hr class='divider'>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Feature importance
# ----------------------------------------------------------------------------
st.markdown("<span class='eyebrow'>Model Explainability</span>", unsafe_allow_html=True)
st.markdown("<p class='section-title'>Top 10 Important Features</p>", unsafe_allow_html=True)

fig = go.Figure()
fig.add_trace(go.Bar(
    x=feature_data["Importance"],
    y=feature_data["Feature"],
    orientation="h",
    marker=dict(
        color=feature_data["Importance"],
        colorscale=[[0, "#1F3A5F"], [1, BLUE]],
    ),
    text=[f"{v:.1%}" for v in feature_data["Importance"]],
    textposition="outside",
    textfont=dict(family="JetBrains Mono, monospace", size=12, color=TEXT),
    hovertemplate="%{y}: %{text}<extra></extra>",
))
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color=TEXT_DIM),
    margin=dict(l=10, r=40, t=10, b=10),
    height=420,
    xaxis=dict(showgrid=True, gridcolor=BORDER, color=TEXT_DIM, zeroline=False, tickformat=".0%"),
    yaxis=dict(showgrid=False, color=TEXT, automargin=True),
    showlegend=False,
)
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# ----------------------------------------------------------------------------
# Footer
# ----------------------------------------------------------------------------
st.markdown(f"""
<div class="footer-bar">
    <span class="footer-ok">● System status: operational</span>
    <span>Model: Random Forest v1.0</span>
    <span>{TOTAL_ACCOUNTS:,} accounts · {TOTAL_FRAUD:,} confirmed fraud cases</span>
    <span>Last refreshed {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
</div>
""", unsafe_allow_html=True)