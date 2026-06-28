import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Consistent colour palette across all charts
COLORS = {
    "primary":   "#1F497D",
    "secondary": "#2E86AB",
    "accent":    "#F6AE2D",
    "positive":  "#2DC653",
    "negative":  "#E63946",
    "segments":  ["#1F497D","#2E86AB","#F6AE2D","#E63946"]
}

def revenue_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Line chart of monthly revenue with MoM % change annotation."""
    fig = px.line(
        df,
        x="order_month",
        y="total_revenue",
        title="Monthly Revenue Trend",
        labels={"order_month": "Month", "total_revenue": "Revenue (R$)"},
        color_discrete_sequence=[COLORS["primary"]]
    )
    fig.update_traces(line_width=2.5, mode="lines+markers")
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        hovermode="x unified",
        title_font_size=16
    )
    return fig

def orders_trend_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart of monthly order volume."""
    fig = px.bar(
        df,
        x="order_month",
        y="total_orders",
        title="Monthly Order Volume",
        labels={"order_month": "Month", "total_orders": "Orders"},
        color_discrete_sequence=[COLORS["secondary"]]
    )
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    return fig

def category_revenue_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart — top 15 categories by revenue."""
    fig = px.bar(
        df.sort_values("total_revenue"),
        x="total_revenue",
        y="product_category",
        orientation="h",
        title="Top 15 Product Categories by Revenue",
        labels={"total_revenue": "Revenue (R$)", "product_category": "Category"},
        color="avg_review_score",
        color_continuous_scale="RdYlGn",
        range_color=[1, 5]
    )
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_colorbar_title="Avg Review"
    )
    return fig

def rfm_segment_chart(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing RFM segments across metrics."""
    fig = px.bar(
        df,
        x="customer_segment",
        y="customer_count",
        color="customer_segment",
        title="Customer Count by RFM Segment",
        labels={"customer_segment": "Segment", "customer_count": "Customers"},
        color_discrete_sequence=COLORS["segments"]
    )
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    return fig

def rfm_scatter_chart(df: pd.DataFrame) -> go.Figure:
    """Bubble chart — segments plotted by avg spend vs avg recency."""
    fig = px.scatter(
        df,
        x="avg_recency_days",
        y="avg_spend",
        size="customer_count",
        color="customer_segment",
        title="Customer Segments — Recency vs Spend",
        labels={
            "avg_recency_days": "Avg Days Since Last Order (lower = better)",
            "avg_spend":        "Avg Total Spend (R$)",
            "customer_segment": "Segment"
        },
        color_discrete_sequence=COLORS["segments"],
        size_max=60
    )
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    return fig

def state_revenue_chart(df: pd.DataFrame) -> go.Figure:
    """Bar chart of revenue by Brazilian state."""
    fig = px.bar(
        df,
        x="customer_state",
        y="total_revenue",
        title="Revenue by State",
        labels={"customer_state": "State", "total_revenue": "Revenue (R$)"},
        color="total_revenue",
        color_continuous_scale="Blues"
    )
    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False
    )
    return fig