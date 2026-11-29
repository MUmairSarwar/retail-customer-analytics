# Upgrade rationale — 29 November 2026

Preserve the public UCI dataset, SQLite, pandas, Streamlit, MIT licence and historical RFM definition. No new repository, SAP claim, cloud platform or forecasting model is needed for this business case.

## Inspection findings and implementation plan

1. Product summaries group sales by code AND description, but join returns only by code. Aggregate at product-code grain before joining; reconcile sales and cancellations across all marts. Include return-only products, countries and months.
2. The flat database supports SQL practice but lacks explicit dimensional relationships. Add a transaction-line fact and customer, product, date and country dimensions with checked keys; retain the original transaction table.
3. Repeat purchasing over the full history is not cohort retention. Add first-observed-purchase cohorts, explicit zero activity, and incomplete-month labels.
4. Add SQL monthly management reporting with LAG and suppression of incomparable partial-month growth rates.
5. Provide Power BI import files, DAX and Power Query examples, relationships and acceptance checks. No claim of a validated PBIX without Power BI Desktop.
6. Add regression fixtures for the actual correctness defects, warehouse reconciliation and dashboard controls; retain the existing CI.
7. Document reproducible results, business decisions and limitations; add a learning and interview guide.

## Employer requirements informing the scope

Inspected official vacancy pages on 29 November 2026. Publication dates are not confirmed, so these are requirements evidence, not a verified last-ten-days shortlist.

| Employer / vacancy | Requirements relevant here | Implemented evidence | Application caveat |
|---|---|---|---|
| [inovisco, Data Analyst — Retail & Sales Analytics, Cologne](https://inovisco.jobs.personio.com/job/2765772) | Retail KPIs, dashboards, management recommendations, quality and recurring reporting; BI tools, SQL a plus | Reconciled KPI marts, executive reporting, Streamlit and Power BI handoff | Permanent full-time; several years of retail analytics and very good German requested. Language gap at A1. |
| [OBI, (Senior) Data Analyst — Category Management & Commercial, Cologne](https://jobs.obi.de/jobs/senior-data-analyst-category-management-commercial-alle-geschlechter/4333c6e6-3e7a-4a59-ac9b-a6b49ee52b48) | Python/R, SQL, BI, complex product data, self-service reports, business communication | Correct product grain, SQL model, reproducible transformations, management explanations | Permanent full-time; senior experience and C2 German make this a stretch, not an immediate priority. |

The role pages also mention capabilities this dataset cannot credibly demonstrate (campaign effectiveness, price elasticity, profit, inventory and assortment simulation). These are deliberately not fabricated. Star-schema and DAX work supports the BI requirements; it is an engineering choice, not a claim that these exact implementations are demanded by each advert.

The profile/CV review supports positioning around mathematics, Python/SQL, reporting and retail operations. Private CV contact details are not copied into this repository. Degree completion, employment claims and historic project dates are not independently reverified by this code upgrade. Existing dates remain intact.

## Additional English-language opportunity

[ABOUT YOU — Data Analyst, Marketing Data Analytics](https://jobs.smartrecruiters.com/ABOUTYOUGmbH/744000162136749): official full-time posting reviewed 29 November 2026. Requires Python/SQL, segmentation, cohort analysis, dashboards, data quality and stakeholder communication; asks for 3+ years of relevant experience and experiment-design skills. This is the closest topical match reviewed, but experience and BigQuery/Looker remain gaps. Posting date is not confirmed on the employer page; do not label it as verified within ten days. The added cohort mart directly demonstrates a named requirement. No campaign attribution or A/B testing outcomes are claimed.
