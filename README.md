# Retail Sales & Profit Analysis

![CI](https://github.com/abhiram-naik/retail-sales-profit-analysis/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)

An end-to-end analysis of **$109.8M of sales (121,253 order lines, Jul 2017 to Jun 2020)** for a
bicycle retailer that sells online and through resellers. The question:
**where does the company actually make money, and where does it lose it?**

**Headline:** the reseller channel brings **73% of revenue but only 4% of gross profit** (0.58%
margin), because reseller bikes are sold at 58% of list price while they cost 59% of list. The
internet channel earns a 41% margin on the same bikes.

> Stack: Python (pandas) for cleaning, **SQL (DuckDB)** for analysis, matplotlib for charts,
> **Power BI** for the interactive dashboard, pytest + GitHub Actions for tests and a reproducibility check.

---

## Key findings

All numbers below are computed by the code in this repo. The full, auto-generated write-up is in
[`reports/FINDINGS.md`](reports/FINDINGS.md).

| # | Finding | Evidence |
|---|---|---|
| 1 | Revenue grew **+117%** from FY2018 ($23.86M) to FY2020 ($51.88M), but gross margin stayed flat (12.7% to 11.2%) | `sql/analysis/01` |
| 2 | **Resellers: 73.3% of revenue, 3.8% of gross profit** (0.58% margin). Internet: 26.7% of revenue, 96.2% of profit (41.15% margin) | `sql/analysis/03` |
| 3 | Root cause: reseller bikes sell at **58.3% of list price** but cost **59.2% of list**, so reseller bikes lost **$990.7K** | `sql/analysis/06`, `04` |
| 4 | **100% of reseller touring-bike lines** are sold below cost (-$1.24M). 21,829 lines in total were sold below cost, losing $3.32M | `sql/analysis/05` |
| 5 | Discounted reseller lines (avg 8.9% off) run at **-33.7% margin** vs 3.1% at full price | `sql/analysis/11` |
| 6 | Australia has the best margin (33.6%); Germany grew fastest (+452% FY19 to FY20); three US regions run under 2% margin | `sql/analysis/07` |
| 7 | **37 of 266 products (14%) earn 80% of gross profit** | `sql/analysis/08` |
| 8 | 37% of internet customers are repeat buyers and bring **77% of internet revenue** | `sql/analysis/10` |

**Recommendations (hypotheses to test, not proven causes):** set a reseller price floor at
standard cost, require approval for discounts on near-cost lines, and invest in internet
repeat purchase, which earns ~40% margin on the same products.

## Charts

| | |
|---|---|
| ![FY KPIs](reports/figures/01_fiscal_year_kpis.png) | ![Channel split](reports/figures/03_channel_split.png) |
| ![Reseller subcategory profit](reports/figures/04_reseller_subcategory_profit.png) | ![Price vs cost](reports/figures/05_reseller_price_vs_cost.png) |
| ![Territory](reports/figures/06_territory.png) | ![Pareto](reports/figures/07_product_pareto.png) |
| ![Monthly trend](reports/figures/02_monthly_trend.png) | ![Customer repeat](reports/figures/08_customer_repeat.png) |

## Power BI dashboard

Four pages: Executive overview, Profitability, Territory & resellers, Products & customers.
[`powerbi/DASHBOARD_SPEC.md`](powerbi/DASHBOARD_SPEC.md) has the data model, layout and a
check table so the dashboard numbers match the Python results;
[`powerbi/measures.dax`](powerbi/measures.dax) has 25+ DAX measures (YoY, fiscal YTD with a
30 June year end, loss lines, price as % of list, repeat customers) and
[`powerbi/theme.json`](powerbi/theme.json) the colour theme.

The report file is [`powerbi/retailSalesProfit.pbix`](powerbi/retailSalesProfit.pbix) (open it in
Power BI Desktop). With no slicers applied it shows the same totals as the Python pipeline:
revenue $109.81M, gross profit $12.55M, gross margin 11.43%, reseller revenue $80.45M at a 0.58% margin.

**1. Overview**: KPIs, monthly revenue by channel, share of revenue vs share of profit, fiscal-year trend.
![Overview page](powerbi/screenshots/1_overview.jpg)

**2. Profitability**: loss lines, reseller profit by subcategory (red = loss), reseller price vs cost as % of list price, margin by category and channel.
![Profitability page](powerbi/screenshots/2_profitability.jpg)

**3. Territory and resellers**: revenue by region, margin by country, reseller business types, territory groups.
![Territory and resellers page](powerbi/screenshots/3_territory_resellers.jpg)

**4. Products and customers**: top 15 products by gross profit, customer and repeat-customer counts, category split, orders and average order value by fiscal year.
![Products and customers page](powerbi/screenshots/4_products_customers.jpg)

## How it works

```
AdventureWorks Sales.xlsx  (Microsoft sample, MIT, checksum-verified)
          │  extract.py     download + read 7 sheets
          ▼
     transform.py           snake_case, -1 keys → NULL, derive discount & gross profit,
          │                 17 data-quality checks (keys, amounts, referential integrity)
          ▼
     load.py ──► data/processed/*.csv   (star schema: 1 fact + 5 dimensions, used by Power BI)
          │  └─► DuckDB warehouse + v_sales view (sql/views.sql)
          ▼
     queries.py             runs the 12 business-question SQL files in sql/analysis/
          │                 → reports/tables/*.csv
          ▼
  charts.py + report.py     → reports/figures/*.png and reports/FINDINGS.md
```

`FINDINGS.md` is generated from the query results, so the write-up can never drift from the
numbers. CI re-runs the whole pipeline from the original source and fails if any table or
finding changes.

### SQL techniques used
Window functions (`SUM() OVER ()` for share of total, running totals for Pareto, `ROW_NUMBER`),
CTEs, `FILTER (WHERE ...)` for pivoting fiscal years, conditional aggregation, and a
**date self-join for year-over-year** (instead of `LAG(12)`, which gives wrong answers when a
month has no sales, as happens in the reseller channel).

## Project structure

```
retail_analysis/        Python package: extract, transform, load, queries, charts, report, pipeline
sql/views.sql           v_sales: fact joined to all dimensions
sql/analysis/01..12     one file per business question, each with a header comment
data/processed/         clean star schema (CSV)
reports/                FINDINGS.md, figures/, tables/
notebooks/              analysis_walkthrough.ipynb (executed, with outputs)
powerbi/                dashboard spec, DAX measures, theme
tests/                  22 tests: transforms, SQL on a hand-made fixture, real-data checks
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m retail_analysis.pipeline                    # downloads the source once (~14 MB)
pytest
```

Offline? `python -m retail_analysis.pipeline --from-processed` uses the committed CSVs.

## Data

Microsoft **AdventureWorks Sales sample** from
[microsoft/powerbi-desktop-samples](https://github.com/microsoft/powerbi-desktop-samples)
(MIT License). AdventureWorks is a fictional company, so the data is realistic but synthetic.
Details, column dictionary and caveats: [`data/README.md`](data/README.md).

**Caveats:** gross profit is sales minus standard product cost (no freight, tax or overheads);
ship date is always order date + 7 days, so delivery analysis is not meaningful; June 2020 is
a partial month.

## License
Code: MIT. Data: MIT, Copyright (c) Microsoft Corporation.
