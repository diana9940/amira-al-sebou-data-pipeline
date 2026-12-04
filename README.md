# Amira Al Sebou: Data Cleaning, Analysis & Dashboard

An end-to-end data project for a baby-gift retail shop, built as an internship data engineering / BI / AI challenge. Raw PostgreSQL data is cleaned with Python and a **local, free LLM** (no external APIs), analysed, and presented in a Streamlit dashboard.

> The dataset is a training dataset and is **not included** in this repository.

---

## 1. The data

- Source: a PostgreSQL dump with **42 tables**, of which **17 are empty** (refunds, inventory, categories, and others).
- Tables used: invoices (409), invoice items (1,213), payments (571), products (461), customers (335), expenses (363), treasury additions (115), partner transactions (79).
- Period covered: **9 Oct 2026 to 21 Nov 2026** (about 6 weeks).

## 2. Stack

| Tool | Purpose |
|---|---|
| PostgreSQL | Database (`amira`) |
| Python, pandas, psycopg | Connection, cleaning, analysis |
| Ollama + `qwen2.5:3b` | **Local, free LLM** running on the same machine |
| Streamlit + Plotly | Dashboard |

## 3. Principles

1. **No deletes, no edits to the original data.** Every fix goes into a new column or file; original columns are untouched.
2. **AI lives inside the code, and runs locally.** The code calls Ollama on `localhost:11434`. No data leaves the machine and no external AI API is used.
3. **Every model decision is logged** (pair, verdict, reason) in CSV files, which serve as the repair log.
4. **Numbers are computed from the data by code.** The few hand-written values are listed under limitations.
5. **Unconfirmed explanations are labelled as assumptions**, not presented as facts.

## 4. Pipeline

Project layout:

```
app.py                dashboard
cleaning.py           shared cleaning helpers and the guard
run_pipeline.py       runs the pipeline steps in order
requirements.txt      dependencies
pipeline/             the 9 pipeline scripts
analysis/             exploratory checks (see section 11)
```

Generated files (the CSV outputs and `exported_tables/`) are written to the project root and are git-ignored.

Run in order by `run_pipeline.py` (each step runs as `py -m pipeline.<script>` from the project root):

| # | Script | What it does | Output |
|---|---|---|---|
| 1 | `export_tables.py` | Export all tables from PostgreSQL | `exported_tables/` |
| 2 | `find_candidates.py` | Find similar product-name pairs (after character/number normalisation) | `candidate_pairs.csv` |
| 3 | `llm_judge.py` | Local LLM decides: same product or not? Plus a rule-based guard | `llm_decisions.csv` |
| 4 | `build_mapping.py` | Merge connected names into groups | `name_mapping.csv` |
| 5 | `apply_mapping.py` | Add a `canonical_name` column to products | `products_clean.csv` |
| 6 | `find_manual_matches.py` | Closest catalogue product for invoice items with no `product_id` | `manual_candidates.csv` |
| 7 | `llm_judge_manual.py` | Local LLM judges those names | `manual_decisions.csv` |
| 8 | `apply_manual.py` | Classify items (`catalog` / `manual_matched` / `no_product_id`) | `invoice_items_clean.csv` |
| 9 | `build_report.py` | Data quality report | `data_quality_report.csv` |

`cleaning.py` holds the shared helpers: Arabic text normalisation, number-word conversion (for example "five" written in Arabic words becomes `5`), and the guard.

### The guard

Small LLMs sometimes say "same product" for two names that differ only by a number, colour or size. After each model verdict, the code compares the numbers (including numbers written as words) and a list of colour/size words. If they differ, the verdict is overridden to "different" and the reason is logged. The word list is short, so the guard only catches what is on it.

## 5. Cleaning results

- Distinct product names: **460 to 414** (45 merged by the LLM + guard, 1 by text normalisation).
- The model judged **217 candidate pairs**: **52** came back "same", the guard overrode **2**, leaving **50 pairs** in **33 groups**.
- Invoice items without `product_id`: **324**. The model judged **77 names**, and only **16 items** were linked.
- **No rows were deleted.**

## 6. Key findings

**Invoices and payments are arithmetically consistent:** item totals match subtotals, invoice totals match subtotal minus discount plus shipping, paid plus remaining equals total, and there are no orphan payments or duplicate receipt numbers.

| Finding | Value |
|---|---|
| Items with no `product_id` | 324 items, **53.9%** of item sales value |
| Items with no cost | The same 324; all other items have a cost |
| Gross margin on items that have a cost | **35.4%** (covers only **46.1%** of sales value) |
| Catalogue products with zero price and cost | 32 (all were sold; the invoice price is treated as authoritative) |
| Products whose cost exceeds their sale price | 63 |
| Items flagged `price_review_status = pending` | 141 |
| Cancelled invoices | 13 (3 have payments recorded) |
| Sales (non-cancelled) | 1,045,974 over 396 invoices; median invoice 1,582 |
| Collected / remaining | 923,748 / 122,227 (**88%** collected) |
| Invoices with a balance | 49; the largest 10 account for **55.8%** of the balance |
| Outlier invoices (above 7,758) | **19** invoices (4.8%) = **27.8%** of sales |
| Week of 26 Oct | Peak caused by one 40,000 invoice; without it, 158,405, in line with other weeks |
| Sales concentration | One sales rep = 51.1% of sales; 5 of 6 reps have invoices |
| Branches | All invoices belong to one branch |
| Zero-sales days | 7 of 44 |

**Treasury:** treasury additions total 3,214,982, including **three transactions of exactly 1,000,000** (on three different days, same user, cash, no branch). The balance is shown both ways (3,221,170 with them, 221,170 without); their meaning is unconfirmed.

**Customers:** 335 customers, 327 of whom bought at least once; every non-cancelled invoice has a customer. **31 customers (9.5%)** bought more than once (**34** if customers sharing a phone number are merged). **The name column does not identify a person**: 335 customers share only 38 distinct names. Phone numbers are not reliable either: 6 numbers are shared by several customers (one number appears on 16 of them), and all 6 groups have different names. The top 10 customers account for **19.6%** of sales. The customer with the most invoices (28) has an average invoice of about 416 against a median of 1,582 and 1.1% of sales; the reason is unexplained. Analysis is therefore by customer ID only, and there is no RFM or retention analysis because the history is about 6 weeks.

## 7. Dashboard

Tabs: **Sales** (weekly and cumulative sales, reps, top products, mean vs median invoice), **Profitability** (best and worst margins, high-revenue low-margin products), **Customers** (one-time vs repeat buyers, share of sales by segment, top 10 customers by customer ID), **Collections & Treasury** (collection rate, a follow-up list of the largest unpaid invoices, treasury balance), and **Data Quality** (headline numbers plus the full report).

## 8. What did not work

**Forecasting:** two simple models (14-day average and a linear trend) were tested on the last 13 days. The mean absolute error was about **71% to 74%** of the daily value, so no forecast is presented as reliable. Likely cause (inference): a short history (44 days) and volatile sales driven by a few large invoices.

## 9. Limitations and unconfirmed assumptions

- **Meaning of `manual_product`:** the flag is `t` on 1,200 of 1,213 items, so it does not distinguish the items without `product_id`. The explanation given was that cashiers add unlisted items by hand (no stock count was done) and an admin enters the cost later. This was not verified against the data for every one of the 324 items.
- **Treasury balance** = payments + additions − expenses − partner withdrawals. This is an assumption about what the tables mean.
- **Invoice age** in the follow-up list is measured from creation date (only 1 of 49 open invoices has a due date), so it is not "overdue".
- **The guard** only catches numbers, colours and sizes on its word list. If the model says "different" for two names that really are the same product, nothing overrides it.
- **Names that differ by a word not on the list** may be merged incorrectly.
- **The first and last weeks are partial**, so comparing them with full weeks is not like-for-like.
- **Customer names do not identify a person** (38 distinct names across 335 customers) and merging by phone is unsafe (shared numbers with different names), so customer analysis uses customer ID only.
- **The dashboard reads CSV files** exported from PostgreSQL by the pipeline, not the database directly.
- The 17 empty tables (including refunds and inventory) are out of scope.

## 10. How to run

1. Install Python, PostgreSQL and Ollama, then pull the model: `ollama pull qwen2.5:3b`.
2. Create the database and import the SQL dump:
   ```
   psql -U postgres -c "CREATE DATABASE amira;"
   set PGCLIENTENCODING=UTF8
   psql -U postgres -d amira -f amira_training_original_invoices_fixed.sql
   ```
3. Install dependencies: `py -m pip install pandas "psycopg[binary]" requests streamlit plotly`
4. Set your PostgreSQL password as an environment variable instead of writing it in the code: `setx PGPASSWORD "your_password"` (then reopen the terminal). The scripts connect to `localhost`, database `amira`, user `postgres`, and psycopg reads the password from `PGPASSWORD`.
5. Run the pipeline (Ollama must be running; about 30 minutes because of the LLM steps): `py run_pipeline.py`. To rerun quickly with the existing LLM decisions: `py run_pipeline.py --skip-llm`.
6. Start the dashboard: `py -m streamlit run app.py`

## 11. Exploration scripts

Scripts in `analysis/`, named `check_*`, `profile_*`, `cols*`, `anomaly_days.py`, `forecast_test.py` and `problem_finder.py` are exploratory checks used to understand the data. They are not part of the pipeline, but they are where the numbers in section 6 come from.
