# Interview notes: Retail Sales & Profit Analysis

Use these to explain the project in an interview. Numbers come from `reports/FINDINGS.md`.

## 30-second pitch
"I analysed three years of sales, $110M across 121K order lines, for a bike company that sells
online and through resellers. I built a pipeline in Python that cleans the data into a star
schema, answered 12 business questions in SQL, and designed a Power BI dashboard. The main
finding was that resellers bring 73% of revenue but only 4% of profit, because reseller bikes
are priced below their cost. Discounted reseller lines run at a -34% margin. Everything is
tested and CI re-runs the pipeline to prove the numbers are reproducible."

## Why this dataset?
- Clear license (MIT, Microsoft), pinned to a commit and checksum-verified, so anyone gets the same numbers.
- It is a real star schema (fact + dimensions), the same shape as a company data warehouse.
- It has both price and cost, so you can analyse **profit**, not just sales.
- Honest caveat: AdventureWorks is a fictional company. Say so if asked.

## Design decisions (and why)
| Decision | Why |
|---|---|
| Star schema (1 fact, 5 dims) | Standard for BI; Power BI works best with it; joins are simple and fast |
| DuckDB for SQL | Real analytical SQL (window functions, `FILTER`, `GROUP BY ALL`) with no server; runs in CI |
| One SQL file per business question | Easy to review, each file has its question in a header comment |
| `v_sales` view | Joins written once; every query starts from the same definition |
| FINDINGS.md generated from results | The write-up cannot drift from the data; no hand-typed numbers |
| CI re-runs the pipeline and `git diff`s results | Proves reproducibility, catches accidental logic changes |
| Pinned source commit + SHA-256 | Source data cannot silently change underneath |

## Data cleaning I did (good to mention: shows attention to detail)
1. **-1 keys:** the source uses -1 for "no customer" on reseller rows. I converted them to NULL so
   counts like "distinct customers" are not inflated by a fake customer.
2. **Hidden discounts:** the `Unit Price Discount Pct` column is 0 on every row, but 3,282 lines
   have Sales Amount below Extended Amount. I derived `discount_amount` from the difference.
   That is how I found that discounted reseller lines lose money.
3. **Missing ship dates:** 2,113 lines from the last week (9 to 15 June 2020) have no ship date
   yet. They are real sales, so I kept them in revenue.
4. **Ship days always 7:** I checked and found zero variation, so I did *not* build a delivery-time
   analysis. It would have been meaningless.
5. **Duplicate product names:** some products have several keys (cost changed over time). For the
   Pareto analysis I grouped by name, not key.
6. **17 validation checks** (unique keys, price x quantity = amount, cost x quantity = total cost,
   referential integrity, channel rules). The pipeline stops if any fail.

## SQL you should be able to explain
- **Share of total:** `SUM(x) * 100.0 / SUM(SUM(x)) OVER ()`: the window runs *after* GROUP BY, over the grouped rows.
- **Pareto running total:** `SUM(gross_profit) OVER (ORDER BY gross_profit DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.
- **Year-over-year:** I join each month to `month_start - INTERVAL 12 MONTH`. I first wrote it with
  `LAG(revenue, 12)`, but the reseller channel has months with no orders, so LAG(12) would compare
  against the wrong month. Great story for "tell me about a bug you found".
- **Pivot with FILTER:** `SUM(revenue) FILTER (WHERE fiscal_year = 'FY2020')`.
- **Conditional aggregation:** `SUM(CASE WHEN gross_profit < 0 THEN 1 ELSE 0 END)`.

## DAX you should be able to explain
- `Gross Margin % = DIVIDE([Gross Profit], [Revenue])`: `DIVIDE` avoids divide-by-zero errors.
- `Revenue FYTD = TOTALYTD([Revenue], dim_date[date], "06-30")`: fiscal year ends 30 June.
- `Revenue Share % = DIVIDE([Revenue], CALCULATE([Revenue], ALL(fact_sales[channel])))`:
  `ALL` removes the channel filter for the denominator.
- Why mark a date table: time-intelligence functions need a continuous date column.
- Measure vs calculated column: measures are computed at query time for the current filter
  context; calculated columns are stored per row.

## Likely questions
**Q: Is the reseller channel really unprofitable?** On gross profit with standard cost, yes for
bikes. But I would check before cutting it: reseller orders are huge ($21K average vs $1K online),
and they may cover fixed costs, bring volume discounts from suppliers, or build the brand.
Standard cost may also be allocated differently per channel. My recommendation is to fix the price
floor, not drop the channel.

**Q: Why did average order value drop from $7.5K to $2.2K?** Mix: internet accessory orders went
from 389 in FY2019 to 17,819 in FY2020. Many small orders pull the average down; it is not a
pricing problem.

**Q: Correlation vs causation?** The price-vs-cost finding is arithmetic (price below cost means
loss), so it is solid. The recommendations (e.g. discounts cause losses) are hypotheses; I would
A/B test a discount cap.

**Q: How would you scale this?** Swap DuckDB for a cloud warehouse (BigQuery/Snowflake), schedule
the pipeline with Airflow or dbt, and connect Power BI to the warehouse with incremental refresh.

**Q: What would you add with more time?** Customer RFM segmentation and cohort retention;
forecasting monthly revenue; price-elasticity analysis on the discounted lines.

## Numbers to remember
- $109.8M revenue, $12.55M gross profit, 11.4% margin, FY2018 to FY2020
- Reseller: 73% revenue, 4% profit, 0.58% margin. Internet: 41% margin
- Reseller bikes: price 58% of list, cost 59% of list
- 37 of 266 products earn 80% of profit
- 37% of online customers repeat; they bring 77% of online revenue
