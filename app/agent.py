import os
import anthropic
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# ── Core function: send any prompt to Claude ──────────────────
def ask_claude(prompt: str, system: str = None) -> str:
    """Sends a prompt to Claude and returns the text response."""
    messages = [{"role": "user", "content": prompt}]
    
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=system or "You are a retail data analyst assistant. Be concise, insightful, and business-focused.",
        messages=messages
    )
    return response.content[0].text


# ── Feature 1: Natural language to SQL ───────────────────────
def nl_to_sql(user_question: str) -> str:
    """
    Takes a plain English question and returns a valid
    Athena SQL query against the Gold layer tables.
    """
    system = """You are an expert SQL analyst working with AWS Athena.
You have access to these Gold layer tables in the olist_db database:

1. gold_orders - columns: order_id, customer_id, customer_unique_id, 
   customer_state, order_status, order_purchase_ts, order_month, 
   product_id, product_category, price, freight_value, 
   total_payment, review_score

2. gold_monthly_sales - columns: order_month, total_revenue, 
   total_orders, avg_order_value, pct_change_vs_prev_month

3. gold_customer_rfm - columns: customer_unique_id, recency_days, 
   frequency, monetary, recency_score, frequency_score, 
   monetary_score, customer_segment

Rules:
- Always use olist_db.table_name format
- Use TRY_CAST for any type conversions
- Only return the SQL query, nothing else
- No markdown, no explanation, just raw SQL
- Always add LIMIT 1000 unless the question asks for aggregates
"""
    prompt = f"Write an Athena SQL query to answer this question: {user_question}"
    return ask_claude(prompt, system)


# ── Feature 2: Automated insight summary ─────────────────────
def generate_insight_summary(
    monthly_df: pd.DataFrame,
    rfm_df: pd.DataFrame,
    category_df: pd.DataFrame
) -> str:
    """
    Takes dataframes from your Gold tables and asks Claude
    to write a professional business insight summary.
    """
    system = """You are a senior retail analyst writing an executive briefing.
Be concise, specific, and actionable. Use bullet points.
Always reference actual numbers from the data provided.
Keep the summary under 300 words."""

    prompt = f"""
Analyse this retail data and write an executive insight summary:

MONTHLY SALES (last 6 months):
{monthly_df.tail(6).to_string(index=False)}

CUSTOMER SEGMENTS:
{rfm_df.to_string(index=False)}

TOP 5 PRODUCT CATEGORIES:
{category_df.head(5).to_string(index=False)}

Write a brief executive summary covering:
1. Revenue trend and momentum
2. Customer health (based on RFM segments)
3. Top performing categories
4. One key risk or opportunity to watch
"""
    return ask_claude(prompt, system)


# ── Feature 3: Anomaly detection ─────────────────────────────
def detect_anomalies(monthly_df: pd.DataFrame) -> str:
    """
    Sends monthly sales data to Claude and asks it to identify
    any unusual patterns, spikes, or drops.
    """
    system = """You are a data analyst specialising in anomaly detection.
Identify unusual patterns in the data provided.
Be specific about which months and what the anomaly is.
Suggest a possible business explanation for each anomaly.
Keep response under 200 words."""

    prompt = f"""
Analyse this monthly sales data for anomalies, unusual spikes or drops:

{monthly_df.to_string(index=False)}

Identify any anomalies and explain what might have caused them.
"""
    return ask_claude(prompt, system)


# ── Feature 4: Answer a question about query results ─────────
def interpret_results(question: str, df: pd.DataFrame) -> str:
    """
    Takes a user's question + the query results and asks Claude
    to interpret what the data means in plain English.
    """
    system = """You are a retail data analyst explaining query results 
to a business stakeholder. Be clear, concise, and highlight 
the most important insight. Under 150 words."""

    prompt = f"""
The user asked: "{question}"

Here are the query results:
{df.head(20).to_string(index=False)}

Explain what this data means in plain English and highlight the key insight.
"""
    return ask_claude(prompt, system)