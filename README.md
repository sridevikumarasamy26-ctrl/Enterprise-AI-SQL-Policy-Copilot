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
