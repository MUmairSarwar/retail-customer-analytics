# Data model and metric contract

## Warehouse

| Table | Grain / key | Meaning |
|---|---|---|
| transactions | One original row, including repeated rows | Standardised source plus quality flags; not an invoice-level table |
| fact_transaction | One source row / line_id | Row-order identifier for this full refresh; not a stable upstream business key |
| dim_customer | One customer_key | String source ID; Unknown includes missing IDs, not one real customer |
| dim_product | One product_key | Stock code; MAX(description) is a deterministic display label, not a historical master record |
| dim_country | One country_key | Transaction geography; not customer domicile |
| dim_date | One date_key | Continuous calendar over observed range plus Unknown; ISO text |

```mermaid
erDiagram
    dim_customer ||--o{ fact_transaction : customer_key
    dim_product ||--o{ fact_transaction : product_key
    dim_country ||--o{ fact_transaction : country_key
    dim_date ||--o{ fact_transaction : date_key
```

`invoice_no` is a degenerate dimension. A fact can be a sale, a cancellation signal or an excluded row. `quantity`, `unit_price`, `line_value` retain source precision; line_value = quantity × unit_price. `is_valid_sale` and `is_return` are integer flags. Sales use the existing positive-quantity/price, description and date rules. Return value uses cancellation-flagged lines with negative line_value. Cancellation means C-prefixed invoice OR negative quantity. It does not establish a fulfilled return. Counts of customers/orders are not additive across dates, countries or products.

## Marts

| Output | Grain | Important fields |
|---|---|---|
| monthly_kpis | Calendar month | revenue, orders, units, customers, return_value, return_units, cancelled_orders, average_order_value, return_value_rate |
| country_kpis | Country | Same value/order concepts; may include return-only countries |
| product_kpis | Stock code | Display description, sold_units, return_units, revenue, return_value, orders, cancelled_orders, return_unit_rate |
| customer_rfm | Known customer | Last purchase, recency_days, frequency, monetary, r/f/m_score, rfm_score, segment |
| segment_kpis | RFM segment | customers, revenue, median_recency_days, median_orders, customer_share, revenue_share |
| monthly_management | Calendar month | revenue, return_value, orders, previous_revenue, is_partial_month, sales_less_cancellations, average_order_value, return_value_rate, revenue_mom_change |
| cohort_retention | Cohort × observed calendar month | cohort_month, year_month, month_index, cohort_size, active_customers, retention_rate, is_partial_month |
| validation.json | Pipeline execution | Source SHA-256, runtime versions, checks and diagnostic counts |

Sales are gross transaction value in GBP, not profit. Sales less cancellations subtracts observed negative cancellation lines; cancellations are not matched to original orders and can cross periods. This is **not certified net accounting revenue**. Return value rate = cancellations / (sales + cancellations); unit rate uses sold and absolute returned quantities. Zero-denominator AOV is undefined, exported blank. Values retain fractional pennies; round only for presentation.

Cohort retention at month k = distinct purchasing customers from a first-observed-purchase cohort in month k / original cohort size. Month zero is 100%. Observed inactivity is zero; future periods have no row and appear blank. A customer can return after skipping a month, so retention need not decrease monotonically. The first cohort includes customers acquired before the extract. The last month is censored; this is descriptive history, not a retention model or causal estimate.

RFM reference date is the day after the latest **known-customer valid sale**. Quintile ties are broken by customer-ID order from the groupby; equal underlying values can receive different scores. The existing rules remain for historical comparability. A one-customer input uses neutral scores of 3. RFM uses the whole observed history and is not a feature suitable for evaluating a predictive model on earlier dates.

## Quality and reproducibility

Full refresh is appropriate for this fixed historical extract. It preserves apparent duplicate rows because the source does not provide a unique order-line ID proving they are errors. The manifest records their number. Keys and joins are checked, every source row is retained, and all three sales/cancellation summaries reconcile to source totals within £0.01. Failures stop the pipeline with an error. Invalid dates prevent complete month allocation and therefore fail reconciliation if value-bearing returns are affected.

The SQLite file is replaced atomically after construction; the set of CSV/report files is not a transactional publication. Run one pipeline process at a time, and use outputs only after successful completion. This is a local analytical case study, not a production SLA service. Downloads and generated fact extracts are ignored by Git; only anonymised public-dataset IDs are used. No credentials, private customer data or CV contact details are needed.
