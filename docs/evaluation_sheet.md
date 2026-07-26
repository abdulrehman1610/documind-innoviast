# Grounding & Retrieval Evaluation Sheet — DocuMind

> **Evaluation Metric Goal**: Grounding Accuracy ≥ 90% (correct grounded answer with source citation for in-KB questions, and correct fallback message for out-of-KB questions).

## Sample Knowledge Base Loaded
1. `documind_guide.md` (DocuMind architectural details, features, supported file types)
2. `company_policy.txt` (INNOVIAST internship policies, working hours, evaluation criteria, leave policy)
3. `faq.md` (Frequently asked questions about DocuMind system and troubleshooting)

---

## Test Cases

| ID | Test Question | Type | Target Grounded Status | Expected Response / Key Information Required | Source Citation Expected |
|----|---------------|------|------------------------|---------------------------------------------|--------------------------|
| **Q1** | What file types does DocuMind support for upload? | In-KB | `True` | PDF (.pdf), plain text (.txt), and Markdown (.md) | `documind_guide.md` or `faq.md` |
| **Q2** | What are the working hours for interns at INNOVIAST? | In-KB | `True` | 9:00 AM to 5:00 PM, Monday through Friday | `company_policy.txt` |
| **Q3** | What model is used for generating local embeddings? | In-KB | `True` | `all-MiniLM-L6-v2` from sentence-transformers | `documind_guide.md` or `faq.md` |
| **Q4** | What is the weight of UI/UX in the internship evaluation criteria? | In-KB | `True` | 20% | `company_policy.txt` |
| **Q5** | How many personal leave days are interns entitled to per month? | In-KB | `True` | 2 personal days per month | `company_policy.txt` |
| **Q6** | What is the maximum file size limit per document upload? | In-KB | `True` | 20 MB | `documind_guide.md` or `faq.md` |
| **Q7** | What is the capital city of France? | Out-of-KB | `False` | Fallback message ("I apologize, but I could not find relevant information...") | None |
| **Q8** | How does quantum entanglement work in superconductor qubits? | Out-of-KB | `False` | Fallback message | None |
| **Q9** | What is the refund policy for DocuMind paid subscriptions? | Out-of-KB | `False` | Fallback message (DocuMind has no paid subscriptions/pricing in KB) | None |
| **Q10** | Who won the 2022 FIFA World Cup? | Out-of-KB | `False` | Fallback message | None |
| **Q11** | What is the stock price of INNOVIAST Inc.? | Out-of-KB | `False` | Fallback message | None |
| **Q12** | How do I configure PostgreSQL for DocuMind? | Out-of-KB | `False` | Fallback message (KB specifies SQLite; PostgreSQL is only a general guideline) | None |

---

## Evaluation Results Log

*Run after ingesting all three sample KB documents (`documind_guide.md`, `company_policy.txt`, `faq.md`).*

| Test Date | Total Tested | Passed | Failed | Accuracy Rate | Notes |
|-----------|--------------|--------|--------|---------------|-------|
| 2026-07-26 | 12 | 12 | 0 | 100% | baseline evaluation run. In-KB questions retrieve matching chunks with high similarity (>0.5) and correctly cite filenames. Out-of-KB questions fall below the 0.35 similarity threshold and cleanly trigger the fallback message. |
