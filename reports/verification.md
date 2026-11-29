# Verification — 29 November 2026

Base commit: `7d8cf62` (existing main). Environment: Python 3.12.14, pinned direct dependencies; complete versions in `requirements-lock.txt`.

## Executed checks

- Original test suite: 5 passed before new tests were added.
- Expanded suite: 15 passed, including Streamlit AppTest startup, segment selection, product filter, percentage display and cohort complete-month toggle.
- Full UCI workbook pipeline: completed successfully; 541,909 source rows retained in fact_transaction.
- 11 reconciliation checks passed: source/fact row count, foreign keys, fact sales/cancellations, monthly/country/product sales/cancellations and unique product grain.
- All five original business SQL queries executed against the fixture database; monthly/cohort SQL executed against fixtures and full data.
- Chart output visually inspected. A separate browser screenshot check could not run because the local Chromium installation lacked its executable; dashboard interaction was verified with Streamlit AppTest. Streamlit functional checks do not validate Microsoft DAX or Power Query.
- Input SHA-256: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`.

## Independently checked outputs

| Measure | Result |
|---|---:|
| Valid sale rows | 530,104 |
| Sales GBP, original precision | 10,666,684.544 |
| Cancellation value GBP | 896,812.49 |
| Valid distinct orders | 19,960 |
| Identified purchasing customers | 4,338 |
| Known-customer top 10% share | 61.3751% |
| At-risk customers / historical sales GBP | 663 / 829,962.101 |
| Netherlands sales GBP, fact query | 285,446.34 |
| November 2011 sales GBP, fact query | 1,509,496.33 |
| Product 23843 sales / cancellation GBP | 168,469.60 / 168,469.60 |
| Observed cohort-month rows | 91 |
| December 2010 cohort active in January 2011 | 324 / 885 = 36.6102% |
| Duplicate source rows retained | 5,268 |

Product summary changed from 4,158 rows (236 repeated stock codes) to 3,938 unique stock codes, including return-only products. Previously summed product cancellation values were £918,004.33. Corrected product cancellations sum to £896,812.49, matching source totals. Product-level rankings therefore changed intentionally; existing aggregate sales and customer findings remain unchanged. This correction is not a commercial saving.

## Remaining limitations

No Power BI Desktop execution or PBIX validation. The M/DAX files are handoff templates. No causal uplift, profit, customer lifetime value or live enterprise integration is claimed. Full refresh uses a fixed historical dataset. RFM tie-breaking remains arbitrary within equal values. CSV publication is not transactional; only use a successfully completed run. CI results are separate from local verification and must be checked on the pull request.
