# Enterprise Text-to-SQL & Policy Compliance Copilot

An enterprise governance and analytics application combining read-only **Text-to-SQL querying**, **citation-backed policy RAG search**, and **automated procurement compliance auditing**.

## Key Capabilities
- **Natural-Language Text-to-SQL Copilot:** Translates business questions into validated read-only `SELECT` SQL queries with interactive Plotly visualizations.
- **Citation-Backed Policy Search:** Retrieves exact policy sections (`FIN-2026-01`, `SEC-2026-04`, `HR-2026-09`) using TF-IDF cosine similarity with source traceability.
- **Automated Expense Audit Engine:** Cross-references 800+ vendor expenses against corporate approval thresholds to flag non-compliant approvals and export audit CSVs.

## Run Locally
```bash
pip install -r requirements.txt
python setup_data.py
python -m streamlit run app.py
```
# Enterprise Text-to-SQL & Policy Compliance Copilot

**[Launch Live Interactive App](YOUR_STREAMLIT_URL_HERE)**

Enterprise operations teams face two recurring bottlenecks: business managers wait days for SQL analysts to pull basic revenue or vendor reports, while procurement teams manually cross-check hundreds of invoices against dense compliance policies—leading to unauthorized spend and audit findings.

This project unifies **natural-language Text-to-SQL querying**, **citation-backed policy retrieval (RAG)**, and **automated procurement compliance auditing** into a single interactive governance copilot with strict read-only database guardrails.

---

## System Architecture

```mermaid
flowchart LR
    A[setup_data.py] --> B[(data/enterprise_ops.db)]
    A --> C[data/policies/*.txt]
    
    B --> D[Text-to-SQL Engine]
    D -->|Read-Only SELECT Guardrail| E[Plotly Visuals & Dataframes]
    
    C --> F[TF-IDF Policy Vectorizer]
    F -->|Cosine Similarity| G[Section-Cited Compliance Answers]
    
    B --> H[Automated Expense Auditor]
    C --> H
    H --> I[Flagged Violations & CSV Export]
```

---

## Core Modules & Governance Guardrails

1. **Natural-Language Text-to-SQL Copilot:**
   - Translates plain-English business questions into structured SQL queries across **3,300+ enterprise records** (`2,500 sales_orders` and `800 vendor_expenses`).
   - Enforces strict **read-only security guardrails** (regex validation blocking `DROP`, `DELETE`, `UPDATE`, `INSERT`, and `ALTER` commands) and renders instant Plotly visualizations.
2. **Citation-Backed Policy RAG Search:**
   - Chunks corporate governance documents (`FIN-2026-01`, `SEC-2026-04`, `HR-2026-09`) by numbered policy sections (`Section X.Y`) and retrieves exact answers using **TF-IDF vectorization and cosine similarity**.
   - Every response displays the exact source document, section number, and confidence score to prevent ungrounded answers.
3. **Automated Procurement Expense Auditor:**
   - Cross-references all **800 vendor expenses** against corporate approval thresholds (`<$5,000` Manager, `$5,000–$25,000` Director, `>$25,000` VP Finance) to flag unauthorized approvals and export audit-ready CSV reports.

---

## Repository Structure

```text
Enterprise-AI-SQL-Policy-Copilot/
├── data/
│   ├── enterprise_ops.db          # SQLite database (sales_orders & vendor_expenses)
│   └── policies/                  # Corporate governance & compliance policy docs
├── app.py                         # Multi-tab Streamlit Copilot & Audit Dashboard
├── setup_data.py                  # Synthetic enterprise data & policy generator
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation & architecture
```

---

## Run Locally

```bash
pip install -r requirements.txt
python setup_data.py
python -m streamlit run app.py
```
