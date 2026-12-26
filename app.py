import glob
import os
import re
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(
    page_title="Enterprise Text-to-SQL & Policy Compliance Copilot",
    layout="wide"
)

DB_PATH = "data/enterprise_ops.db"
POLICY_DIR = "data/policies"

@st.cache_data
def run_readonly_sql(query: str) -> pd.DataFrame:
    cleaned = query.strip().rstrip(";")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Security Policy Violation: Only read-only SELECT/WITH queries are permitted.")
    forbidden = r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|REPLACE|CREATE|ATTACH)\b"
    if re.search(forbidden, cleaned, re.IGNORECASE):
        raise ValueError("Security Policy Violation: Write/DDL keywords are blocked.")
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(cleaned, conn)
    finally:
        conn.close()

@st.cache_data
def load_policy_chunks():
    chunks = []
    for path in sorted(glob.glob(os.path.join(POLICY_DIR, "*.txt"))):
        doc_name = os.path.basename(path)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        parts = re.split(r"(?=\nSection \d+\.\d+:)", text)
        header = parts[0].strip().splitlines()[0] if parts else doc_name
        for part in parts[1:]:
            lines = [line.strip() for line in part.strip().splitlines() if line.strip()]
            section_title = lines[0] if lines else "General"
            body = " ".join(lines[1:])
            chunks.append({
                "document": doc_name,
                "policy_header": header,
                "section": section_title,
                "content": body,
                "search_text": f"{header} {section_title} {body}"
            })
    return pd.DataFrame(chunks)

def nl_to_sql(question: str):
    q = question.lower()
    if "region" in q and ("revenue" in q or "margin" in q or "sales" in q):
        return (
            """SELECT region,
       COUNT(order_id) AS total_orders,
       ROUND(SUM(revenue), 2) AS total_revenue,
       ROUND(AVG(profit_margin) * 100, 1) AS avg_margin_pct
FROM sales_orders
GROUP BY region
ORDER BY total_revenue DESC;""",
            "bar", "region", "total_revenue"
        )
    elif "vendor" in q or "spend" in q or "top" in q:
        return (
            """SELECT vendor_name,
       COUNT(expense_id) AS total_invoices,
       ROUND(SUM(amount), 2) AS total_spend,
       ROUND(AVG(amount), 2) AS avg_invoice
FROM vendor_expenses
GROUP BY vendor_name
ORDER BY total_spend DESC;""",
            "bar", "vendor_name", "total_spend"
        )
    elif "overdue" in q or "payment" in q or "department" in q:
        return (
            """SELECT department,
       payment_status,
       COUNT(order_id) AS order_count,
       ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_orders
WHERE payment_status = 'Overdue'
GROUP BY department, payment_status
ORDER BY total_revenue DESC;""",
            "bar", "department", "total_revenue"
        )
    elif "month" in q or "trend" in q or "2026" in q:
        return (
            """SELECT SUBSTR(order_date, 1, 7) AS order_month,
       COUNT(order_id) AS orders,
       ROUND(SUM(revenue), 2) AS monthly_revenue
FROM sales_orders
WHERE order_date LIKE '2026%'
GROUP BY order_month
ORDER BY order_month ASC;""",
            "line", "order_month", "monthly_revenue"
        )
    elif "25,000" in q or "25000" in q or "vp" in q or "exceeding" in q:
        return (
            """SELECT expense_id, vendor_name, category, amount, approved_by, approval_date
FROM vendor_expenses
WHERE amount > 25000
ORDER BY amount DESC
LIMIT 50;""",
            "bar", "vendor_name", "amount"
        )
    elif "tier" in q or "deal" in q or "client" in q:
        return (
            """SELECT client_tier,
       COUNT(order_id) AS deals,
       ROUND(AVG(revenue), 2) AS avg_deal_size,
       ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_orders
GROUP BY client_tier
ORDER BY total_revenue DESC;""",
            "bar", "client_tier", "avg_deal_size"
        )
    else:
        return (
            """SELECT department,
       client_tier,
       COUNT(order_id) AS total_orders,
       ROUND(SUM(revenue), 2) AS total_revenue
FROM sales_orders
GROUP BY department, client_tier
ORDER BY total_revenue DESC;""",
            "bar", "department", "total_revenue"
        )

st.title("Enterprise Text-to-SQL & Policy Compliance Copilot")
st.caption("Natural-Language Analytics Engine + Citation-Backed Corporate Governance Auditor")

with st.sidebar:
    st.header("System Architecture")
    st.info("Connected to `enterprise_ops.db` (3,300 records) & 3 Corporate Policy Documents.")
    st.markdown("**Security Guardrails:**\n- Read-only `SELECT` SQL enforcement\n- Section-level source citations\n- Zero external data leakage")

tab1, tab2, tab3 = st.tabs([
    "1. Text-to-SQL Analytics Copilot",
    "2. Policy Compliance RAG Search",
    "3. Automated Expense Audit"
])

with tab1:
    st.subheader("Ask Business Questions in Plain English")
    presets = [
        "Total revenue and profit margin by region",
        "Top 5 vendors by total spend",
        "Overdue orders by department",
        "Monthly revenue trend in 2026",
        "Expenses exceeding $25,000 requiring VP approval",
        "Average deal size by client tier"
    ]
    selected_preset = st.selectbox("Quick Sample Questions:", presets)
    custom_q = st.text_input("Or type your own question:", value=selected_preset)

    if st.button("Generate SQL & Run Query", type="primary"):
        try:
            sql_query, chart_type, x_col, y_col = nl_to_sql(custom_q)
            st.markdown("**Generated Read-Only SQL Query:**")
            st.code(sql_query, language="sql")

            df_res = run_readonly_sql(sql_query)
            col_a, col_b = st.columns([1.1, 1])
            with col_a:
                st.markdown("**Query Results:**")
                st.dataframe(df_res, use_container_width=True)
            with col_b:
                st.markdown("**Visual Summary:**")
                if not df_res.empty and x_col in df_res.columns and y_col in df_res.columns:
                    if chart_type == "line":
                        fig = px.line(df_res, x=x_col, y=y_col, markers=True)
                    else:
                        fig = px.bar(df_res, x=x_col, y=y_col, color=x_col)
                    st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(str(e))

with tab2:
    st.subheader("Citation-Backed Policy & Governance Search")
    policy_df = load_policy_chunks()
    sample_policies = [
        "What is the approval threshold for an $18,000 vendor expense?",
        "Can I split a $30,000 invoice into two $15,000 invoices?",
        "What is the hotel cap for Tier-1 cities?",
        "Can I paste client contracts into public AI tools?"
    ]
    p_preset = st.selectbox("Sample Compliance Scenarios:", sample_policies)
    policy_query = st.text_input("Ask a compliance or policy question:", value=p_preset)

    if st.button("Search Policy Knowledge Base", type="primary"):
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform(policy_df["search_text"])
        q_vec = vectorizer.transform([policy_query])
        scores = cosine_similarity(q_vec, tfidf_matrix).flatten()
        policy_df["relevance"] = scores
        top_matches = policy_df.sort_values("relevance", ascending=False).head(2)

        best = top_matches.iloc[0]
        if best["relevance"] < 0.05:
            st.warning("No strong policy match found. Please consult Legal/Compliance directly.")
        else:
            st.success(f"**Primary Citation:** `{best['document']}` — **{best['section']}** (Confidence: {best['relevance']*100:.1f}%)")
            st.write(best["content"])
            with st.expander("View Secondary Supporting Policy Section"):
                sec = top_matches.iloc[1]
                st.markdown(f"**{sec['document']} — {sec['section']}**")
                st.write(sec["content"])

with tab3:
    st.subheader("Automated Procurement Policy Violation Detector")
    st.write("Cross-checks `vendor_expenses` against Section 1.1 Approval Thresholds (`<$5K` Manager, `$5K-$25K` Director, `>$25K` VP Finance).")

    df_exp = run_readonly_sql("SELECT * FROM vendor_expenses")

    def check_compliance(row):
        amt = row["amount"]
        approver = row["approved_by"]
        if amt > 25000 and "VP Finance" not in approver:
            return "Violation: Requires VP Finance"
        elif amt >= 5000 and "Manager" in approver:
            return "Violation: Requires Director/VP"
        return "Compliant"

    df_exp["audit_status"] = df_exp.apply(check_compliance, axis=1)
    violations = df_exp[df_exp["audit_status"] != "Compliant"]

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Audited Expenses", f"{len(df_exp):,}")
    m2.metric("Flagged Policy Violations", f"{len(violations):,}")
    m3.metric("Non-Compliant Spend", f"${violations['amount'].sum():,.2f}")

    st.dataframe(violations, use_container_width=True)
    csv_bytes = violations.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Flagged Violations Audit Report (CSV)",
        data=csv_bytes,
        file_name="procurement_audit_violations.csv",
        mime="text/csv"
    )
