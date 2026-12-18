import os
import httpx
import streamlit as st
import plotly.express as px

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="NEXUS | Financial Risk Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_TIMEOUT = 15
ANALYSIS_TIMEOUT = 180

# ==========================================================
# FUTURISTIC UI THEME
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #080d18;
    --panel: #111a2b;
    --panel-light: #162238;
    --border: rgba(135, 166, 210, 0.15);
    --text: #e8f0ff;
    --muted: #8b9bb5;
    --blue: #4f8cff;
    --cyan: #35d5e8;
    --green: #31d6a0;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(39, 91, 173, 0.17), transparent 35%),
        radial-gradient(ellipse at 90% 20%, rgba(27, 184, 205, 0.09), transparent 30%),
        var(--bg);
    color: var(--text);
    font-family: 'Manrope', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(8, 13, 24, 0.75);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101a2c 0%, #0b1220 100%);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    font-family: 'Manrope', sans-serif;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: var(--text) !important;
    font-family: 'Manrope', sans-serif !important;
    letter-spacing: -0.6px;
}

p, label, span {
    font-family: 'Manrope', sans-serif;
}

[data-testid="stMetric"] {
    background: transparent;
}

[data-testid="stPlotlyChart"] {
    background: transparent;
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
}

.stButton > button,
.stFormSubmitButton > button {
    border: 1px solid rgba(79, 140, 255, 0.45);
    background: linear-gradient(110deg, #2867d7, #287fba);
    color: white;
    border-radius: 9px;
    font-weight: 700;
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: var(--cyan);
    box-shadow: 0 0 20px rgba(53, 213, 232, 0.2);
    transform: translateY(-1px);
}

.stTextArea textarea {
    background: #101a2b !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}

.stTextInput input {
    background: #101a2b !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid var(--border);
}

.stTabs [data-baseweb="tab"] {
    color: var(--muted);
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: var(--cyan) !important;
}

hr {
    border-color: var(--border);
}

.metric-card {
    background: linear-gradient(145deg, rgba(22, 34, 56, 0.96), rgba(13, 23, 40, 0.96));
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 19px 20px;
    min-height: 125px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.12);
    position: relative;
    overflow: hidden;
}

.metric-card:after {
    content: "";
    position: absolute;
    top: 0;
    right: 0;
    width: 75px;
    height: 3px;
    background: linear-gradient(90deg, var(--blue), var(--cyan));
}

.metric-label {
    color: #91a4c1;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.1px;
}

.metric-value {
    color: #f0f6ff;
    font-size: 1.55rem;
    font-weight: 800;
    margin-top: 12px;
    overflow-wrap: anywhere;
}

.metric-foot {
    color: #6f86a8;
    font-size: 0.72rem;
    margin-top: 5px;
}

.hero {
    background: linear-gradient(115deg, rgba(28, 63, 119, 0.65), rgba(14, 35, 57, 0.85));
    border: 1px solid rgba(85, 153, 255, 0.25);
    border-radius: 20px;
    padding: 28px 30px;
    margin-bottom: 25px;
    box-shadow: 0 15px 45px rgba(0,0,0,0.18);
}

.hero-eyebrow {
    color: #5de0ee;
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #f2f7ff;
    font-size: 2rem;
    font-weight: 800;
    margin-top: 8px;
    letter-spacing: -1px;
}

.hero-subtitle {
    color: #a9bddb;
    font-size: 0.9rem;
    margin-top: 8px;
}

.section-label {
    color: #6d8dbb;
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.panel {
    background: rgba(17, 26, 43, 0.82);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 18px;
}

.status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    background: #31d6a0;
    border-radius: 50%;
    box-shadow: 0 0 10px #31d6a0;
    margin-right: 8px;
}

.small-muted {
    color: #8496b2;
    font-size: 0.78rem;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# API CONFIGURATION
# ==========================================================

st.sidebar.markdown("""
<div style="padding: 12px 0 22px 0;">
    <div style="color:#35d5e8;font-size:0.7rem;letter-spacing:2px;">
        FINANCIAL INTELLIGENCE
    </div>
    <div style="font-size:1.5rem;font-weight:800;color:#eef5ff;">
        NEXUS <span style="color:#4f8cff;">◈</span>
    </div>
    <div style="color:#8194b2;font-size:0.72rem;">
        AGENTIC RISK PLATFORM
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### WORKSPACE")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Portfolio Intelligence",
        "AI Risk Analyst"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.markdown("### CONNECTION")

api_url = st.sidebar.text_input(
    "API Base URL",
    value=os.getenv("API_URL", "http://127.0.0.1:8000")
).rstrip("/")

refresh = st.sidebar.button(
    "↻  Refresh Portfolio Data",
    use_container_width=True
)

if refresh:
    st.cache_data.clear()

st.sidebar.markdown("""
<div style="margin-top:25px;color:#8194b2;font-size:0.7rem;line-height:1.8;">
    <b style="color:#a9bddb;">SYSTEM</b><br>
    FastAPI · PostgreSQL<br>
    LangGraph · Gemini · Tavily<br><br>
    <span style="color:#35d5e8;">●</span> Portfolio data is cached for 60 seconds.
</div>
""", unsafe_allow_html=True)

# ==========================================================
# API FUNCTIONS
# ==========================================================

def fetch_api(endpoint):
    response = httpx.get(
        f"{api_url}{endpoint}",
        timeout=API_TIMEOUT
    )
    response.raise_for_status()
    return response.json()

@st.cache_data(ttl=60)
def load_portfolio_data(base_url):
    def get(endpoint):
        response = httpx.get(
            f"{base_url}{endpoint}",
            timeout=API_TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    return {
        "summary": get("/portfolio/summary"),
        "loan_types": get("/portfolio/loan-types"),
        "dpd": get("/portfolio/dpd")
    }

def format_inr(value):
    return f"INR {value:,.2f}"

def metric_card(label, value, footnote):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-foot">{footnote}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def style_chart(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Manrope",
            color="#b9c8df",
            size=11
        ),
        margin=dict(l=15, r=15, t=55, b=15),
        title=dict(
            font=dict(size=15, color="#e8f0ff"),
            x=0.02
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a9bddb")
        ),
        xaxis=dict(
            gridcolor="rgba(135,166,210,0.10)",
            zerolinecolor="rgba(135,166,210,0.10)"
        ),
        yaxis=dict(
            gridcolor="rgba(135,166,210,0.10)",
            zerolinecolor="rgba(135,166,210,0.10)"
        )
    )
    return fig

# ==========================================================
# BACKEND HEALTH AND DATA
# ==========================================================

try:
    health = fetch_api("/health/ready")

    if health.get("status") != "ready":
        st.error("Backend or database is not ready.")
        st.stop()

    portfolio = load_portfolio_data(api_url)

except httpx.HTTPError as error:
    st.error(f"Backend connection failed: {error}")
    st.info(
        "Start FastAPI and verify that PostgreSQL is available."
    )
    st.stop()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()

summary = portfolio["summary"]
loan_types = portfolio["loan_types"]
dpd_data = portfolio["dpd"]

# ==========================================================
# HEADER
# ==========================================================

st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">◈ INTELLIGENT RISK MONITORING SYSTEM</div>
    <div class="hero-title">Financial Risk Command Center</div>
    <div class="hero-subtitle">
        Real-time portfolio visibility · Exposure intelligence ·
        Multi-agent AI analysis
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="section-label">
    <span class="status-dot"></span> SYSTEM ONLINE · DATABASE CONNECTED
</div>
""", unsafe_allow_html=True)

# ==========================================================
# PORTFOLIO OVERVIEW
# ==========================================================

if page == "Overview":

    st.subheader("Portfolio Overview")
    st.caption("Key indicators from the connected loan portfolio.")

    k1, k2, k3, k4 = st.columns(4)

    with k1:
        metric_card(
            "Total Loans",
            f"{summary['total_loans']:,}",
            "Loans in the portfolio"
        )

    with k2:
        metric_card(
            "Outstanding Exposure",
            format_inr(summary["total_outstanding"]),
            "Current outstanding balance"
        )

    with k3:
        metric_card(
            "Defaulted Loans",
            f"{summary['defaulted_loans']:,}",
            "Loans marked as defaulted"
        )

    with k4:
        metric_card(
            "Default Rate",
            f"{summary['default_rate']:.2f}%",
            "Portfolio default percentage"
        )

    st.write("")

    k5, k6 = st.columns(2)

    with k5:
        metric_card(
            "Total Principal",
            format_inr(summary["total_principal"]),
            "Original principal amount"
        )

    with k6:
        metric_card(
            "Active Loan Categories",
            str(len(loan_types)),
            "Distinct loan types"
        )

    st.divider()

    st.subheader("Risk Intelligence")

    chart1, chart2 = st.columns(2)

    with chart1:
        if loan_types:
            fig = px.bar(
                loan_types,
                x="loan_type",
                y="total_outstanding",
                color="default_rate",
                color_continuous_scale="Blues",
                title="Outstanding Exposure by Loan Type",
                labels={
                    "loan_type": "Loan Type",
                    "total_outstanding": "Outstanding (INR)",
                    "default_rate": "Default Rate (%)"
                }
            )
            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

    with chart2:
        if loan_types:
            fig = px.pie(
                loan_types,
                names="loan_type",
                values="total_loans",
                hole=0.68,
                title="Portfolio Distribution by Loan Count"
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )
            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

    st.subheader("Default Rate Comparison")

    if loan_types:
        fig = px.bar(
            loan_types,
            x="loan_type",
            y="default_rate",
            color="default_rate",
            color_continuous_scale="Turbo",
            title="Default Rate Across Loan Categories",
            labels={
                "loan_type": "Loan Type",
                "default_rate": "Default Rate (%)"
            }
        )
        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True
        )

# ==========================================================
# PORTFOLIO INTELLIGENCE
# ==========================================================

elif page == "Portfolio Intelligence":

    st.subheader("Portfolio Intelligence")
    st.caption(
        "Explore exposure, loan categories and delinquency indicators."
    )

    tab1, tab2, tab3 = st.tabs([
        "Loan Categories",
        "DPD Analytics",
        "Data Explorer"
    ])

    with tab1:

        if loan_types:

            fig = px.bar(
                loan_types,
                x="loan_type",
                y="total_outstanding",
                color="loan_type",
                title="Outstanding Exposure by Loan Type",
                labels={
                    "loan_type": "Loan Type",
                    "total_outstanding": "Outstanding (INR)"
                }
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

            fig = px.bar(
                loan_types,
                x="loan_type",
                y="default_rate",
                color="default_rate",
                color_continuous_scale="Reds",
                title="Default Rate by Loan Type",
                labels={
                    "loan_type": "Loan Type",
                    "default_rate": "Default Rate (%)"
                }
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

            st.dataframe(
                loan_types,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No loan category data available.")

    with tab2:

        if dpd_data:

            col1, col2 = st.columns(2)

            with col1:
                fig = px.bar(
                    dpd_data,
                    x="days_past_due",
                    y="total_exposure",
                    title="Exposure by Days Past Due",
                    labels={
                        "days_past_due": "Days Past Due",
                        "total_exposure": "Exposure (INR)"
                    }
                )
                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

            with col2:
                fig = px.line(
                    dpd_data,
                    x="days_past_due",
                    y="average_pd",
                    markers=True,
                    title="Average Probability of Default",
                    labels={
                        "days_past_due": "Days Past Due",
                        "average_pd": "Average PD (%)"
                    }
                )
                fig.update_traces(
                    line=dict(width=3),
                    marker=dict(size=8)
                )
                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

            st.dataframe(
                dpd_data,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No DPD data available.")

    with tab3:

        st.markdown("#### Portfolio Summary")
        st.json(summary)

        st.markdown("#### Loan Category Records")
        st.dataframe(
            loan_types,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("#### DPD Records")
        st.dataframe(
            dpd_data,
            use_container_width=True,
            hide_index=True
        )

# ==========================================================
# AI RISK ANALYST
# ==========================================================

elif page == "AI Risk Analyst":

    st.subheader("AI Risk Analyst")
    st.caption(
        "Interact with the LangGraph multi-agent financial analysis system."
    )

    st.markdown("""
    <div class="panel">
        <div style="color:#35d5e8;font-size:0.72rem;letter-spacing:1.5px;">
            AI ANALYSIS ENGINE
        </div>
        <div style="color:#e8f0ff;font-size:1.1rem;font-weight:800;margin-top:8px;">
            Ask. Analyze. Understand.
        </div>
        <div class="small-muted" style="margin-top:7px;">
            SQL Analytics · Risk Analysis · Web Research · Report Generation
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    with st.form("analysis_form"):

        user_query = st.text_area(
            "Your financial risk question",
            placeholder=(
                "Example: Analyze the loan portfolio and identify "
                "which loan type has the highest default rate."
            ),
            height=140
        )

        submitted = st.form_submit_button(
            "◈  Execute AI Analysis",
            use_container_width=True
        )

    if submitted:

        if len(user_query.strip()) < 5:
            st.warning("Enter a question containing at least 5 characters.")

        else:

            try:
                with st.spinner(
                    "AI agents are processing your request..."
                ):

                    response = httpx.post(
                        f"{api_url}/analyze",
                        json={"query": user_query.strip()},
                        timeout=ANALYSIS_TIMEOUT
                    )

                    response.raise_for_status()
                    result = response.json()

                st.session_state["analysis_report"] = result["report"]
                st.session_state["selected_agents"] = (
                    result["selected_agents"]
                )
                st.session_state["analysis_query"] = result["query"]

                st.success("Analysis completed successfully.")

            except httpx.HTTPStatusError as error:
                st.error(
                    f"Analysis failed with HTTP "
                    f"{error.response.status_code}."
                )
                st.code(error.response.text)

            except httpx.HTTPError as error:
                st.error(f"Backend communication error: {error}")

            except Exception as error:
                st.error(f"Unexpected error: {error}")

    if "analysis_report" in st.session_state:

        st.divider()
        st.markdown("### Analysis Report")

        st.caption(
            f"Query: {st.session_state['analysis_query']}"
        )

        agents = st.session_state["selected_agents"]

        st.markdown("**Agents selected by supervisor**")

        if agents:
            st.write("  ·  ".join(agents))
        else:
            st.write("No specialist agent information returned.")

        st.markdown(st.session_state["analysis_report"])

        st.download_button(
            label="↓  Download Analysis Report",
            data=st.session_state["analysis_report"],
            file_name="financial_risk_analysis.md",
            mime="text/markdown",
            use_container_width=True
        )

# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:12px;color:#657995;font-size:0.72rem;">
    NEXUS FINANCIAL RISK INTELLIGENCE · AGENTIC AI PLATFORM<br>
    Synthetic portfolio data · Illustrative analysis only
</div>
""", unsafe_allow_html=True)