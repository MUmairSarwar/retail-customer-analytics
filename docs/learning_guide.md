# Technical walkthrough and interview preparation

## Business problem

A retailer needs to know what sold, where cancellations concentrate, which customers account for revenue and whether customer cohorts return. These questions support investigation and planning. The extract cannot establish profit, campaign uplift or future customer value. Start a stakeholder conversation by agreeing definitions and decisions before choosing a chart.

## Reproduce the work

Use Python 3.12, the version used for verification. From the repository root:

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python -m src.pipeline
.venv/bin/streamlit run app.py
```

On Windows use `.venv\Scripts\python.exe` and `.venv\Scripts\streamlit.exe`. The first run downloads the UCI spreadsheet. Review `data/processed/validation.json` before interpreting reports. Match its SHA-256 when comparing runs. The primary requirements are pinned; `requirements-lock.txt` records the complete verified environment.

Open `data/processed/retail.db` in a SQLite viewer, or run:

```python
import sqlite3
from pathlib import Path
import pandas as pd
with sqlite3.connect('data/processed/retail.db') as connection:
    result = pd.read_sql_query(Path('sql/monthly_management.sql').read_text(), connection)
    print(result)
```

## Walkthrough by component

1. **Acquisition — src/download_data.py.** Download the fixed UCI ZIP only when the workbook is absent. Extract the named workbook to a temporary file before replacement so an interrupted write is not mistaken for a complete dataset. No private credentials are required.
2. **Cleaning — src/clean.py.** Standardise names, parse numeric/date columns, use nullable customer IDs, and calculate transaction flags. Preserve all rows for audit. Examine raw-versus-valid counts before aggregation. Missing IDs remain in sales but do not become a fictional customer in RFM.
3. **Python marts — src/pipeline.py.** Split valid sales from negative cancellation values. Group products by stock code, not by description. Outer joins retain return-only entities. A deterministic description is only a display label. Ratios follow aggregation, so they are weighted correctly.
4. **Segmentation — src/rfm.py.** Group known customers; count distinct invoices, sum sales, and calculate days since last purchase. Rank into quintiles and apply the documented rules in order. Tie-breaking is deterministic but arbitrary; it is preserved rather than silently changing existing findings.
5. **Persistence — build_database.** Write transactions and summaries into a temporary SQLite file, create the warehouse and indexes, check dimension references, then replace the database. The old flat table remains available to existing queries.
6. **Dimensional model — sql/warehouse.sql.** One source line becomes one fact row. Four dimensions contain unique keys. An Unknown member avoids dropping missing-key facts during joins. Invoice numbers remain in the fact because they are useful identifiers without a separate descriptive entity.
7. **SQL marts.** `monthly_management.sql` uses calendar dates, conditional sums, distinct order counts and LAG. `cohort_retention.sql` first reduces multiple lines/orders to one customer-month, then constructs cohort/month combinations so absent activity is represented by zero.
8. **Reconciliation — src/warehouse.py.** Compare fact and summary sales/cancellations with source totals; check fact count, product uniqueness and foreign keys. A failure raises an exception instead of producing a successful validation manifest. CSVs are not an atomic publication, so use them only after the complete run succeeds.
9. **Presentation — app.py.** Show performance, RFM, product exceptions and management/cohort outputs. Return percentages are scaled for the Streamlit numeric format. The complete-month checkbox changes cohort visibility; it does not change the definition of the original cohort denominator.
10. **Power BI.** Follow `powerbi/README.md` on Windows. Check relationships and totals before designing visuals. The repository supplies validated extracts and unexecuted DAX/M templates; a PBIX still requires Desktop validation.

## Mathematics and interpretation

For valid sale lines S, revenue R = sum over S of quantity × unit price. Cancellation value C is the sum of absolute negative cancellation line values. AOV = R / number of distinct valid invoices. Value cancellation rate = C / (R+C). This denominator differs from C/R; a 50% rate under the first definition means cancellation value equals sales value.

A product with two descriptions is still one stock code. If each description-level sale row joins to the same cancellation total C, summing the result repeats C. Aggregate both sides to a common key before joining. Test a product with two descriptions and one return; the returned quantity must remain one.

Let cohort c contain N_c customers whose first observed sale occurs in month c. If A_(c,k) of those customers buy in calendar month c+k, retention r_(c,k)=A_(c,k)/N_c. Count customers, not invoices. A future month is unobserved, not zero. Customers can reactivate, so the curve is not a survival curve and need not be monotone.

Top-decile concentration sorts customer sales descending and takes ceil(0.10 × customer_count). The denominator includes only known-customer sales. It must not be described as 61.4% of all sales. SQL NTILE distributes extra customers into the earliest buckets; use customer ID as a secondary sort key for reproducibility.

Month-on-month change = current revenue / previous revenue - 1. A partial month is incomparable to a full month, so the management mart withholds this value. This is a simple descriptive comparison, not a seasonally adjusted forecast.

## Decisions to be able to defend

- SQLite keeps this half-million-row historical case reproducible without cloud costs. Scale or concurrency could justify a different warehouse later.
- Full refresh avoids pretending the fixed source is a live transactional feed. Stable source IDs and change semantics would be prerequisites for incremental loads.
- We retain apparent duplicates because identical fields do not prove duplicate business events without an order-line key.
- Monetary values preserve source precision; presentation rounds to pounds/pennies. Floating-point reconciliation uses an absolute one-penny tolerance. A production finance ledger would need an agreed fixed-decimal accounting policy.
- Stock-code grain fixes double counting. Description changes remain auditable in transactions; the dimension is not a Type 2 history implementation.
- At-risk historical sales are not recoverable revenue. A randomized offer/holdout experiment, response outcomes and costs are needed before claiming uplift or ROI.

## SQL practice

1. Reconcile valid sales from transactions and fact_transaction. Expected difference: within £0.01.
2. Find stock codes with more than one distinct valid-sales description. Join their cancellation totals to description-level sales to reproduce the original bug, then correct it.
3. Calculate November 2011 sales by country with dimensions. Compare each result with the flat transaction table.
4. Compute the top 10% share using ROW_NUMBER and a total-customer count. Match `kpis.json` within numerical tolerance.
5. Rebuild cohort retention without reading the saved mart. Check month zero is one, denominators stay constant and no future period exists.
6. Add a three-month rolling sales mean using a window frame. Exclude incomplete months and explain why a rolling mean is not a validated forecast.

## Python practice

1. Build a fixture with a changed product description and a return-only stock code. Assert sales and returns reconcile.
2. Modify one generated table by £1 and call reconcile; confirm it fails.
3. Compare RFM quintiles with equal-value-aware percentile ranks. Report how many segment assignments change; do not overwrite baseline outputs before documenting the tradeoff.
4. Quantify the sales share with missing customer IDs and compare it with the row share. Explain why these need not agree.
5. Add a unit test for a return-only month and a zero AOV denominator.
6. Re-run after reversing source row order. Totals and customer segmentation should agree; line_id may change because it is a refresh-local identifier.

## Independent practical tasks

Complete the Power BI report and its acceptance checks. Then produce a one-page November management commentary with three observations, two investigation proposals and one limitation. Finally, present the analysis to a nontechnical friend and ask them to explain the difference between gross sales, cancellations and profit. Keep these as your own practice work; do not claim them completed before doing them.

## Technical interview questions and answers

1. **What is your fact-table grain?** One original transaction line, including invalid and cancellation lines, with flags controlling metrics. It is not one order.
2. **What bug did the upgrade fix?** Description-level sales joined to code-level returns could repeat return totals. I aligned aggregation grain and added reconciliation/regression tests.
3. **Why use a star schema?** It separates measures from descriptive filters and makes one-to-many joins explicit. Unique dimension keys prevent fan-out.
4. **How did you validate the output?** Source/fact row counts, key integrity and sales/cancellation totals across monthly, country and product marts; small fixtures exercise known edge cases, and the full source run checks real data.
5. **Why not drop missing customer IDs?** Their transactions still contribute to sales. They are excluded from customer behaviour analysis because identity is unknown.
6. **Is RFM a churn prediction model?** No. It is a historical rule-based grouping. It has no future outcome validation and cannot estimate a churn probability.
7. **How do cohorts differ from repeat customers?** Repeat rate asks whether a customer bought at least twice anywhere in the extract. Cohorts compare purchasing activity at equal elapsed months from first observed purchase.
8. **Why can cohort retention rise later?** Customers can skip a month and return. This is periodic activity retention, not uninterrupted survival.
9. **How do you prevent leakage?** This is descriptive analysis rather than a predictive benchmark. For prediction, compute features using only data available at the scoring date and validate on later periods; never use final-history RFM for an earlier split.
10. **Why not call sales minus cancellations net revenue?** The extract does not match returns to original orders or supply tax/accounting treatment. It is a transparent transaction-value proxy.
11. **How do you handle ratios in BI?** Aggregate numerators and denominators in the current filter context, then divide. Averaging monthly AOV or return percentages generally gives the wrong overall rate.
12. **What does LAG provide?** The prior calendar month's aggregate for growth calculations. The calendar ensures no missing month is silently treated as the previous month.
13. **What is the Power BI status?** CSV inputs and a relationship/measure handoff exist; DAX/M require Desktop execution and acceptance testing. The working dashboard is Streamlit.
14. **What would production require?** Stable upstream keys, agreed data contracts, access controls, monitored scheduling, transactional publication, backup/recovery and ownership. These are deployment requirements, not implemented commercial claims.
15. **What would demonstrate business benefit?** A defined decision, measured baseline, controlled intervention and actual costs/outcomes. Historical segment size alone does not prove savings.

## Two-minute presentation

“My project turns a public retail transaction extract into a reproducible reporting system for sales, cancellations and customer behaviour. I used the UCI Online Retail dataset, which contains about 542,000 lines from one UK retailer. This is an independent historical case study, not a client deployment.

I used Python to clean the data and define consistent metrics, then SQLite to build a transaction-line fact table with customer, product, country and date dimensions. During review, I identified a reporting problem: the same stock code can have multiple descriptions, which can duplicate cancellation totals after a join. I corrected the aggregation grain and added tests that reconcile the summary tables with source values.

The analysis reports roughly £10.67 million in gross sales across 19,960 orders. The top ten percent of identified customers account for 61.4 percent of known-customer sales. I kept that denominator explicit because about a quarter of source rows have no customer ID.

I also added monthly management reporting and customer cohort retention. The cohort analysis distinguishes observed inactivity from periods we have not observed, and the dashboard flags the incomplete final month. A Streamlit dashboard presents these results, with extracts and instructions prepared for a separate Power BI implementation.

For a retailer, this supports prioritising customer and product investigations. I do not claim profit or retention uplift because the dataset lacks costs and campaign outcomes. The main value I can demonstrate is reliable analysis: clear definitions, reproducible SQL and Python, automated checks and an explanation of what the numbers can and cannot tell a manager.”

Use this script only after reproducing the work and completing enough practice to explain and modify the implementation yourself. Adapt first-person wording to your actual understanding and contribution.
