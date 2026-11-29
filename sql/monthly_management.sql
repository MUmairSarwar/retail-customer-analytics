WITH totals AS (
 SELECT d.year_month,
 SUM(CASE WHEN is_valid_sale=1 THEN line_value ELSE 0 END) AS revenue,
 SUM(CASE WHEN is_return=1 THEN -line_value ELSE 0 END) AS return_value,
 COUNT(DISTINCT CASE WHEN is_valid_sale=1 THEN invoice_no END) AS orders
 FROM dim_date d LEFT JOIN fact_transaction f USING(date_key)
 WHERE d.year_month IS NOT NULL GROUP BY d.year_month
), lagged AS (
 SELECT *, LAG(revenue) OVER (ORDER BY year_month) AS previous_revenue,
 CASE WHEN date(year_month || '-01','+1 month','-1 day') >
 (SELECT MAX(date_key) FROM dim_date WHERE date_key <> 'Unknown')
 OR date(year_month || '-01') < (SELECT MIN(date_key) FROM dim_date WHERE date_key <> 'Unknown')
 THEN 1 ELSE 0 END AS is_partial_month FROM totals
)
SELECT *, revenue-return_value AS sales_less_cancellations,
 revenue/NULLIF(orders,0) AS average_order_value,
 return_value/NULLIF(revenue+return_value,0) AS return_value_rate,
 CASE WHEN is_partial_month=0 AND LAG(is_partial_month) OVER (ORDER BY year_month)=0
 THEN revenue/NULLIF(previous_revenue,0)-1 END AS revenue_mom_change
FROM lagged ORDER BY year_month;
