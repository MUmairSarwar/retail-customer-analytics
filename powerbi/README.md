# Power BI handoff — Desktop validation outstanding

The pipeline generates real CSV extracts; there is **no PBIX and no validated Power BI dashboard** in this repository. DAX and M are implementation templates reviewed against the SQL metric definitions, not executed in a Microsoft engine. The Streamlit dashboard is the runnable demonstration.

1. Run `python -m src.pipeline`. Use `data/processed/powerbi/` (generated locally, not committed).
2. In Power BI Desktop, create a Text parameter `RootFolder` with that absolute folder path and a trailing separator. Create a blank query `ImportRetailTable` using `import_table.pq`.
3. Create five queries named exactly `fact_transaction`, `dim_customer`, `dim_product`, `dim_country`, `dim_date`, each calling the function with its name. Disable load for the function. Keep all keys as Text, including numeric-looking customer/product IDs. Do not infer numeric identifiers.
4. Create these single-direction 1:* relationships from dimension to fact:

| Dimension key | Fact key |
|---|---|
| dim_customer.customer_key | customer_key |
| dim_product.product_key | product_key |
| dim_country.country_key | country_key |
| dim_date.date_key | date_key |

5. Add each measure from `measures.dax` separately. Format GBP measures as currency, rates as percentages and counts as whole numbers. Do not sum precomputed ratios or multiply DAX rates by 100.
6. Create an overview page: sales, cancellations, orders, AOV; monthly sales by `dim_date.year_month`; country revenue; product return-rate table filtered to Sold Units >= 100 and Returned Units >= 10. Label December 2011 as partial.
7. Import `monthly_management.csv` and `cohort_retention.csv` as **disconnected summary tables** for separate pages. They are pre-aggregated; do not imply country/product slicers affect these pages. Cohort matrix rows: cohort_month; columns: month_index; value: retention_rate (one row per cell). Hide partial months by default; preserve blanks for unobserved cells.
8. Acceptance checks: unfiltered sales £10,666,684.544; cancellation value £896,812.49; orders 19,960; known purchasing customers 4,338. Match the current `kpis.json` and `monthly_management.csv` after refresh, within £0.01. Filter Netherlands, November 2011 and product 23843 separately and compare with SQL. Confirm one-to-many relationships and unknown members; test zero denominators; then save a PBIX and capture screenshots.

Date keys include an Unknown member and remain text. This handoff does not implement native DAX date intelligence. To add it, create a proper Date-typed calendar, define the treatment of unknown dates, mark the date table, and test incomplete-period comparisons. Do not mark the text key as a date table.

References: [Microsoft star schema guidance](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema), [DIVIDE behaviour](https://learn.microsoft.com/en-us/dax/best-practices/dax-divide-function-operator).
