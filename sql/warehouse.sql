-- One fact row per source row. Unknown members preserve missing keys.
CREATE TABLE dim_customer AS
SELECT DISTINCT COALESCE(customer_id, 'Unknown') AS customer_key FROM transactions;
CREATE UNIQUE INDEX pk_customer ON dim_customer(customer_key);
CREATE TABLE dim_product AS
SELECT COALESCE(stock_code, 'Unknown') AS product_key, MAX(description) AS description
FROM transactions GROUP BY COALESCE(stock_code, 'Unknown');
CREATE UNIQUE INDEX pk_product ON dim_product(product_key);
CREATE TABLE dim_country AS
SELECT DISTINCT COALESCE(country, 'Unknown') AS country_key FROM transactions;
CREATE UNIQUE INDEX pk_country ON dim_country(country_key);
CREATE TABLE dim_date AS
WITH RECURSIVE dates(d) AS (
 SELECT date(MIN(invoice_date)) FROM transactions
 UNION ALL SELECT date(d, '+1 day') FROM dates
 WHERE d < (SELECT date(MAX(invoice_date)) FROM transactions)
)
SELECT d AS date_key, substr(d, 1, 7) AS year_month FROM dates WHERE d IS NOT NULL
UNION ALL SELECT 'Unknown', NULL;
CREATE UNIQUE INDEX pk_date ON dim_date(date_key);
CREATE TABLE fact_transaction (
 line_id INTEGER PRIMARY KEY,
 invoice_no TEXT,
 customer_key TEXT NOT NULL REFERENCES dim_customer(customer_key),
 product_key TEXT NOT NULL REFERENCES dim_product(product_key),
 country_key TEXT NOT NULL REFERENCES dim_country(country_key),
 date_key TEXT NOT NULL REFERENCES dim_date(date_key),
 quantity REAL, unit_price REAL, line_value REAL,
 is_valid_sale INTEGER NOT NULL, is_return INTEGER NOT NULL
);
INSERT INTO fact_transaction
SELECT rowid, invoice_no, COALESCE(customer_id, 'Unknown'),
 COALESCE(stock_code, 'Unknown'), COALESCE(country, 'Unknown'),
 COALESCE(date(invoice_date), 'Unknown'), quantity, unit_price, line_value,
 is_valid_sale, CASE WHEN is_cancellation = 1 AND line_value < 0 THEN 1 ELSE 0 END
FROM transactions;
CREATE INDEX idx_fact_date ON fact_transaction(date_key);
CREATE INDEX idx_fact_customer ON fact_transaction(customer_key);
