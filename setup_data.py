import os
import random
import sqlite3
from datetime import datetime, timedelta

def build_knowledge_base():
    os.makedirs("data/policies", exist_ok=True)
    random.seed(42)

    db_path = "data/enterprise_ops.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE sales_orders (
        order_id TEXT PRIMARY KEY,
        order_date TEXT NOT NULL,
        region TEXT NOT NULL,
        department TEXT NOT NULL,
        client_tier TEXT NOT NULL,
        revenue REAL NOT NULL,
        profit_margin REAL NOT NULL,
        payment_status TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE vendor_expenses (
        expense_id TEXT PRIMARY KEY,
        vendor_name TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        approved_by TEXT NOT NULL,
        approval_date TEXT NOT NULL
    )
    """)

    regions = ["North", "South", "East", "West"]
    departments = ["Cloud Services", "Cybersecurity", "Data Analytics", "ERP Consulting"]
    tiers = ["Enterprise", "Mid-Market", "SMB"]
    statuses = ["Paid", "Pending", "Overdue"]
    base_date = datetime(2025, 1, 1)

    sales_rows = []
    for i in range(1, 2501):
        dt = (base_date + timedelta(days=random.randint(0, 700))).strftime("%Y-%m-%d")
        sales_rows.append((
            f"ORD_{i:04d}",
            dt,
            random.choice(regions),
            random.choice(departments),
            random.choice(tiers),
            round(random.uniform(5000, 150000), 2),
            round(random.uniform(0.12, 0.45), 2),
            random.choices(statuses, weights=[0.72, 0.18, 0.10])[0]
        ))

    cursor.executemany("INSERT INTO sales_orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", sales_rows)

    vendors = ["Apex Cloud", "BlueWave Logistics", "NovaTech Systems", "PrimeOffice Supply", "Vertex Consulting"]
    categories = ["Software Licenses", "Travel", "Subcontractors", "Cloud Hosting"]
    approvers = ["R. Sharma (Manager)", "A. Nair (Director)", "K. Patel (VP Finance)"]

    expense_rows = []
    for i in range(1, 801):
        dt = (base_date + timedelta(days=random.randint(0, 700))).strftime("%Y-%m-%d")
        expense_rows.append((
            f"EXP_{i:04d}",
            random.choice(vendors),
            random.choice(categories),
            round(random.uniform(500, 60000), 2),
            random.choice(approvers),
            dt
        ))

    cursor.executemany("INSERT INTO vendor_expenses VALUES (?, ?, ?, ?, ?, ?)", expense_rows)
    conn.commit()
    conn.close()

    policies = {
        "procurement_and_expense_policy.txt": """CORPORATE PROCUREMENT & EXPENSE COMPLIANCE POLICY (DOC-ID: FIN-2026-01)

Section 1.1: Approval Authority Thresholds
All vendor purchases and employee expenses require formal sign-off prior to payment:
- Expenses under $5,000 require direct Department Manager approval.
- Expenses between $5,000 and $25,000 require Regional Director approval and two vendor quotes.
- Expenses exceeding $25,000 require VP Finance sign-off and formal Procurement Committee review.

Section 1.2: Split-Invoicing Prohibition
Splitting a single purchase or vendor contract into multiple smaller invoices to bypass approval thresholds is strictly prohibited and triggers an immediate Internal Audit investigation.

Section 1.3: Reimbursement & Payment Terms
Standard vendor payment terms are Net-30 days. Employee expense claims must be submitted within 30 calendar days of the transaction date with itemized receipts attached for any expense over $50.""",

        "data_privacy_and_ai_governance.txt": """ENTERPRISE DATA PRIVACY & AI GOVERNANCE POLICY (DOC-ID: SEC-2026-04)

Section 2.1: Personally Identifiable Information (PII) Protection
Customer names, tax IDs, bank details, and contact records are classified as Restricted Data. Exporting raw PII to unencrypted local drives or personal email accounts is strictly forbidden.

Section 2.2: Generative AI & External LLM Usage
Employees must never paste confidential client contracts, financial statements, or proprietary source code into public external AI tools. Only approved internal enterprise copilots with zero data-retention guarantees may be used.

Section 2.3: Record Retention & SOC2 Audit Logging
All financial transactions, vendor invoices, and database access logs must be retained for a minimum of 7 years to comply with statutory and SOC2 Type II audit requirements.""",

        "remote_work_and_travel_policy.txt": """GLOBAL TRAVEL & HYBRID WORK POLICY (DOC-ID: HR-2026-09)

Section 3.1: Flight & Rail Booking Lead Time
Domestic flights must be booked at least 14 days in advance using Economy Class. Business Class is permitted only for international flights exceeding 8 hours with VP approval.

Section 3.2: Hotel & Daily Meal Caps
Standard hotel accommodations are capped at $250 per night in Tier-1 metro cities and $160 per night in Tier-2 cities. Daily meal allowances are capped at $65 per day; alcohol is non-reimbursable.

Section 3.3: International Travel Security Clearance
All international client travel requires Global Security clearance and travel insurance registration at least 10 business days prior to departure."""
    }

    for filename, content in policies.items():
        with open(os.path.join("data/policies", filename), "w", encoding="utf-8") as f:
            f.write(content)

    print("Success! Created data/enterprise_ops.db (2,500 sales_orders, 800 vendor_expenses)")
    print("Success! Created 3 policy documents inside data/policies/")

if __name__ == "__main__":
    build_knowledge_base()
