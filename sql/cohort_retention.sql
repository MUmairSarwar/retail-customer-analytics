-- First OBSERVED purchase cohort; not acquisition or causal campaign impact.
WITH activity AS (
 SELECT DISTINCT customer_key, d.year_month
 FROM fact_transaction f JOIN dim_date d USING(date_key)
 WHERE is_valid_sale = 1 AND customer_key <> 'Unknown'
), cohorts AS (
 SELECT customer_key, MIN(year_month) AS cohort_month FROM activity GROUP BY customer_key
), sizes AS (
 SELECT cohort_month, COUNT(*) AS cohort_size FROM cohorts GROUP BY cohort_month
), months AS (
 SELECT DISTINCT year_month FROM dim_date WHERE year_month IS NOT NULL
), counts AS (
 SELECT c.cohort_month, a.year_month, COUNT(*) AS active_customers
 FROM cohorts c JOIN activity a USING(customer_key) GROUP BY c.cohort_month, a.year_month
)
SELECT s.cohort_month, m.year_month,
 (CAST(substr(m.year_month,1,4) AS INTEGER)-CAST(substr(s.cohort_month,1,4) AS INTEGER))*12
 +CAST(substr(m.year_month,6,2) AS INTEGER)-CAST(substr(s.cohort_month,6,2) AS INTEGER) AS month_index,
 s.cohort_size, COALESCE(c.active_customers,0) AS active_customers,
 1.0*COALESCE(c.active_customers,0)/s.cohort_size AS retention_rate,
 CASE WHEN date(m.year_month || '-01','+1 month','-1 day') >
 (SELECT MAX(date_key) FROM dim_date WHERE date_key <> 'Unknown') THEN 1 ELSE 0 END AS is_partial_month
FROM sizes s JOIN months m ON m.year_month >= s.cohort_month
LEFT JOIN counts c ON c.cohort_month=s.cohort_month AND c.year_month=m.year_month
ORDER BY s.cohort_month, m.year_month;
