# Executive summary

## Business problem

A retail manager needs a reliable view of sales, cancelled orders and customer behaviour so that marketing and operations teams can focus on the right customers, markets and products.

## Main findings

- Valid sales generated **£10,666,685** from **19,960 orders**. Average order value was **£534**.
- Cancelled and returned lines represented **£896,812**, or **7.8%** of sales plus return value.
- The strongest month was **2011-11**, with **£1,509,496** in sales.
- Outside the UK, **Netherlands** was the largest market with **£285,446** in sales.
- **65.6%** of identified customers placed at least two orders.
- The top 10% of identified customers generated **61.4%** of known-customer revenue.
- The **At risk** segment contains **663 customers** and represents **£829,962** in historical sales.

## Recommended actions

1. Design a controlled reactivation experiment for high-value At risk customers; historical revenue is not predicted recoverable sales.
2. Review the highest-cancellation products for data-entry, description, packing or fulfilment problems before increasing promotion.
3. Investigate the observed late-year peak for staffing planning; one year does not establish recurring seasonality.
4. Protect data quality: **24.9%** of source rows have no customer ID, so customer-level results should not be treated as a complete view of all sales.
5. Test selected non-UK markets, starting with the strongest current market, while tracking order value and return rate.

## Products to review

- Paper Craft , Little Birdie: 50.0% unit return rate (80,995 returned units).
- Rotating Silver Angels T-Light Hldr: 49.7% unit return rate (9,376 returned units).
- Medium Ceramic Top Storage Jar: 48.8% unit return rate (74,494 returned units).
- Set Of 3 Babushka Stacking Tins: 48.1% unit return rate (255 returned units).
- Pantry Chopping Board: 45.0% unit return rate (946 returned units).

## Important limitations

- The data covers one retailer and about one year, so results should not be generalised to all retail businesses.
- Customer IDs are missing for some transactions. These sales are included in sales KPIs but excluded from RFM segmentation.
- A cancelled line is treated as a return/cancellation signal. The dataset does not provide a reason code, margin or inventory cost.
- The final December 2011 period is incomplete and should not be compared directly with full months.
- Gross sales include orders later cancelled; the 80,995-unit Paper Craft order is a notable example. Cancellation values are not matched to original purchases.
- Product reporting now aggregates by stock code before joining returns, preventing description changes from multiplying returned quantities.
- Cohort retention describes first observed purchase, not verified customer acquisition or causal campaign performance. See monthly_management.csv and cohort_retention.csv for the supporting tables.
