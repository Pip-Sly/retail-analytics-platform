import os
import pandas as pd
from pyathena import connect
from dotenv import load_dotenv

load_dotenv()

def get_athena_connection():
    """Creates and returns an Athena connection."""
    return connect(
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        s3_staging_dir=f"s3://{os.getenv('S3_SILVER_BUCKET')}/athena-results/",
        region_name=os.getenv("AWS_REGION"),
        schema_name="olist_db"
    )

def run_query(sql: str) -> pd.DataFrame:
    """
    Runs any SQL query against Athena and returns the result
    as a pandas DataFrame. Uses st.cache_data (set in the app)
    to avoid re-querying on every page refresh.
    """
    conn = get_athena_connection()
    return pd.read_sql(sql, conn)

# ── Pre-written queries for each Gold table ──────────────────

def get_monthly_sales() -> pd.DataFrame:
    return run_query("""
        SELECT
            order_month,
            total_revenue,
            total_orders,
            avg_order_value,
            pct_change_vs_prev_month
        FROM olist_db.gold_monthly_sales
        ORDER BY order_month
    """)

def get_orders(state_filter: str = None) -> pd.DataFrame:
    where = f"WHERE customer_state = '{state_filter}'" if state_filter else ""
    return run_query(f"""
        SELECT
            order_id,
            customer_state,
            product_category,
            price,
            total_payment,
            review_score,
            order_month
        FROM olist_db.gold_orders
        {where}
        LIMIT 50000
    """)

def get_rfm_segments() -> pd.DataFrame:
    return run_query("""
        SELECT
            customer_segment,
            COUNT(customer_unique_id)   AS customer_count,
            ROUND(AVG(monetary), 2)     AS avg_spend,
            ROUND(AVG(recency_days), 0) AS avg_recency_days,
            ROUND(AVG(frequency), 1)    AS avg_frequency
        FROM olist_db.gold_customer_rfm
        GROUP BY customer_segment
        ORDER BY avg_spend DESC
    """)

def get_category_performance() -> pd.DataFrame:
    return run_query("""
        SELECT
            product_category,
            ROUND(SUM(price), 2)          AS total_revenue,
            COUNT(DISTINCT order_id)       AS total_orders,
            ROUND(AVG(review_score), 2)    AS avg_review_score
        FROM olist_db.gold_orders
        WHERE product_category IS NOT NULL
        GROUP BY product_category
        ORDER BY total_revenue DESC
        LIMIT 15
    """)

def get_state_revenue() -> pd.DataFrame:
    return run_query("""
        SELECT
            customer_state,
            ROUND(SUM(price), 2)     AS total_revenue,
            COUNT(DISTINCT order_id) AS total_orders
        FROM olist_db.gold_orders
        GROUP BY customer_state
        ORDER BY total_revenue DESC
    """)