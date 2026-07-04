
from app.agent import nl_to_sql, generate_insight_summary, detect_anomalies, interpret_results
from app.athena import run_query
import streamlit as st
import pandas as pd
from app.athena import (
    get_monthly_sales,
    get_rfm_segments,
    get_category_performance,
    get_state_revenue,
    get_orders
)
from app.charts import (
    revenue_trend_chart,
    orders_trend_chart,
    category_revenue_chart,
    rfm_segment_chart,
    rfm_scatter_chart,
    state_revenue_chart
)

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Retail Analytics Platform",
    page_icon="📊",
    layout="wide"
)

# ── Cache queries so Athena isn't hit on every interaction ────
@st.cache_data(ttl=3600)   # cache for 1 hour
def load_monthly_sales():   return get_monthly_sales()

@st.cache_data(ttl=3600)
def load_rfm():             return get_rfm_segments()

@st.cache_data(ttl=3600)
def load_categories():      return get_category_performance()

@st.cache_data(ttl=3600)
def load_states():          return get_state_revenue()

# ── Sidebar ───────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/color/96/combo-chart--v1.png", width=60)
st.sidebar.title("Retail Analytics")
st.sidebar.markdown("**Smart Retail Platform**  \nPowered by AWS Athena + AI")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigate",
    [
        "📈 Sales Overview",
        "🗺️ Regional Analysis", 
        "👥 Customer Segments",
        "🛍️ Product Performance",
        "🤖 AI Assistant"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Data: Olist Brazilian E-Commerce  \nStack: S3 · Athena · Streamlit · Claude AI")

# ══════════════════════════════════════════════════════════════
# PAGE 1 — SALES OVERVIEW
# ══════════════════════════════════════════════════════════════
if page == "📈 Sales Overview":
    st.title("📈 Sales Overview")
    st.markdown("Monthly revenue trends and core business KPIs across all delivered orders.")

    df_sales = load_monthly_sales()

    # ── KPI cards ────────────────────────────────────────────
    total_revenue   = df_sales["total_revenue"].sum()
    total_orders    = df_sales["total_orders"].sum()
    avg_order_val   = total_revenue / total_orders if total_orders else 0
    latest_mom      = df_sales["pct_change_vs_prev_month"].iloc[-1] if len(df_sales) else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💰 Total Revenue",      f"R$ {total_revenue:,.0f}")
    col2.metric("📦 Total Orders",        f"{int(total_orders):,}")
    col3.metric("🧾 Avg Order Value",     f"R$ {avg_order_val:,.2f}")
    col4.metric("📅 MoM Revenue Change",  f"{latest_mom:.1f}%",
                delta=f"{latest_mom:.1f}%")

    st.divider()

    # ── Charts ───────────────────────────────────────────────
    col_l, col_r = st.columns(2)
    with col_l:
        st.plotly_chart(revenue_trend_chart(df_sales), use_container_width=True)
    with col_r:
        st.plotly_chart(orders_trend_chart(df_sales),  use_container_width=True)

    # ── Raw data expander ────────────────────────────────────
    with st.expander("View raw monthly data"):
        st.dataframe(
            df_sales.rename(columns={
                "order_month":              "Month",
                "total_revenue":            "Revenue (R$)",
                "total_orders":             "Orders",
                "avg_order_value":          "Avg Order Value",
                "pct_change_vs_prev_month": "MoM %"
            }),
            use_container_width=True
        )

# ══════════════════════════════════════════════════════════════
# PAGE 2 — REGIONAL ANALYSIS
# ══════════════════════════════════════════════════════════════
elif page == "🗺️ Regional Analysis":
    st.title("🗺️ Regional Analysis")
    st.markdown("Revenue and order distribution across Brazilian states.")

    df_states = load_states()

    col1, col2, col3 = st.columns(3)
    col1.metric("🏆 Top State",         df_states.iloc[0]["customer_state"])
    col2.metric("💰 Top State Revenue", f"R$ {df_states.iloc[0]['total_revenue']:,.0f}")
    col3.metric("🌎 States Covered",    len(df_states))

    st.divider()
    st.plotly_chart(state_revenue_chart(df_states), use_container_width=True)

    st.subheader("All States Breakdown")
    st.dataframe(
        df_states.rename(columns={
            "customer_state": "State",
            "total_revenue":  "Revenue (R$)",
            "total_orders":   "Orders"
        }),
        use_container_width=True,
        hide_index=True
    )

# ══════════════════════════════════════════════════════════════
# PAGE 3 — CUSTOMER SEGMENTS
# ══════════════════════════════════════════════════════════════
elif page == "👥 Customer Segments":
    st.title("👥 Customer Segments")
    st.markdown("RFM-based segmentation: Champions, New/Promising, At Risk, and Hibernating customers.")

    df_rfm = load_rfm()

    # KPI cards per segment
    cols = st.columns(len(df_rfm))
    for i, row in df_rfm.iterrows():
        cols[i].metric(
            row["customer_segment"],
            f"{int(row['customer_count']):,} customers",
            f"R$ {row['avg_spend']:,.0f} avg spend"
        )

    st.divider()

    col_l, col_r = st.columns(2)
    with col_l:
        st.plotly_chart(rfm_segment_chart(df_rfm), use_container_width=True)
    with col_r:
        st.plotly_chart(rfm_scatter_chart(df_rfm), use_container_width=True)

    with st.expander("View segment details"):
        st.dataframe(df_rfm, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════
# PAGE 4 — PRODUCT PERFORMANCE
# ══════════════════════════════════════════════════════════════
elif page == "🛍️ Product Performance":
    st.title("🛍️ Product Performance")
    st.markdown("Top 15 product categories by revenue, coloured by customer review score.")

    df_cat = load_categories()

    col1, col2, col3 = st.columns(3)
    col1.metric("🏆 Top Category",       df_cat.iloc[0]["product_category"])
    col2.metric("💰 Top Category Revenue", f"R$ {df_cat.iloc[0]['total_revenue']:,.0f}")
    col3.metric("⭐ Best Reviewed",
                df_cat.loc[df_cat["avg_review_score"].idxmax(), "product_category"])

    st.divider()
    st.plotly_chart(category_revenue_chart(df_cat), use_container_width=True)

    with st.expander("View category data"):
        st.dataframe(
            df_cat.rename(columns={
                "product_category":  "Category",
                "total_revenue":     "Revenue (R$)",
                "total_orders":      "Orders",
                "avg_review_score":  "Avg Review"
            }),
            use_container_width=True,
            hide_index=True
        )
# ══════════════════════════════════════════════════════════════
# PAGE 5 — AI ASSISTANT
# ══════════════════════════════════════════════════════════════
elif page == "🤖 AI Assistant":
    st.title("🤖 AI Assistant")
    st.markdown("Ask questions about your data in plain English, get automated insights, and detect anomalies.")

    # ── Tabs for each AI feature ──────────────────────────────
    tab1, tab2, tab3 = st.tabs([
        "💬 Ask a Question",
        "📋 Insight Summary",
        "🚨 Anomaly Detection"
    ])

    # ── TAB 1: Natural language Q&A ──────────────────────────
    with tab1:
        st.subheader("Ask anything about your data")
        st.markdown("Type a question in plain English — the AI will convert it to SQL, run it, and explain the results.")

        # Example questions to help the user
        st.markdown("**Example questions:**")
        examples = [
            "What are the top 5 product categories by revenue?",
            "Which state has the highest average review score?",
            "How many champion customers do we have?",
            "What was the best month for sales?"
        ]
        cols = st.columns(2)
        for i, example in enumerate(examples):
            if cols[i % 2].button(example, key=f"ex_{i}"):
                st.session_state.nl_question = example

        # Question input
        question = st.text_input(
            "Your question:",
            value=st.session_state.get("nl_question", ""),
            placeholder="e.g. What are the top 5 states by revenue?"
        )

        if st.button("Ask AI", type="primary") and question:
            with st.spinner("Converting to SQL..."):
                sql = nl_to_sql(question)

            st.subheader("Generated SQL")
            st.code(sql, language="sql")

            with st.spinner("Running query on Athena..."):
                try:
                    results_df = run_query(sql)
                    st.subheader("Query Results")
                    st.dataframe(results_df, use_container_width=True)

                    with st.spinner("Interpreting results..."):
                        interpretation = interpret_results(question, results_df)
                    st.subheader("AI Interpretation")
                    st.info(interpretation)

                except Exception as e:
                    st.error(f"Query failed: {str(e)}")
                    st.markdown("Try rephrasing your question.")

    # ── TAB 2: Automated insight summary ─────────────────────
    with tab2:
        st.subheader("Automated Executive Summary")
        st.markdown("Claude analyses your latest Gold layer data and writes a business insight report.")

        if st.button("Generate Insight Summary", type="primary"):
            with st.spinner("Loading data and generating insights..."):
                monthly_df   = load_monthly_sales()
                rfm_df       = load_rfm()
                category_df  = load_categories()
                summary      = generate_insight_summary(monthly_df, rfm_df, category_df)

            st.subheader("Executive Summary")
            st.markdown(summary)
            st.caption(f"Generated automatically by Claude AI from live Athena data")

    # ── TAB 3: Anomaly detection ─────────────────────────────
    with tab3:
        st.subheader("Sales Anomaly Detection")
        st.markdown("Claude scans your monthly sales trend and flags anything unusual.")

        if st.button("Detect Anomalies", type="primary"):
            with st.spinner("Scanning for anomalies..."):
                monthly_df = load_monthly_sales()
                anomalies  = detect_anomalies(monthly_df)

            st.subheader("Anomaly Report")
            st.markdown(anomalies)        