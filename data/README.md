# Data

## Source
**AdventureWorks Sales sample**, from Microsoft's
[powerbi-desktop-samples](https://github.com/microsoft/powerbi-desktop-samples) repository,
file `AdventureWorks Sales Sample/AdventureWorks Sales.xlsx`, pinned to commit
`5b70f4219e748558394ecec59ba08c8fdd05e964`.

- **License:** MIT License, Copyright (c) Microsoft Corporation (see the source repository's `LICENSE`).
- **What it is:** sales data for AdventureWorks, a *fictional* bicycle manufacturer that Microsoft uses
  for demos. The data is realistic but synthetic: it is not a real company's sales.
- **SHA-256 of the workbook:** `76fe718fb7806bc06f96b07f8e6835af22c1667f59157225cae6163827856df8`
  (the pipeline refuses to run if the downloaded file does not match).

## Folders
| Folder | Content | In git? |
|---|---|---|
| `raw/` | The original workbook, downloaded by `python -m retail_analysis.pipeline` | No |
| `processed/` | Clean star schema as CSV (input for SQL and Power BI) | Yes |
| `warehouse.duckdb` | DuckDB database rebuilt on every run | No |

## Processed tables
| Table | Rows | Grain |
|---|---|---|
| `fact_sales` | 121,253 | one sales order line |
| `dim_date` | 1,461 | one day (1 Jul 2017 to 30 Jun 2021; sales stop 15 Jun 2020) |
| `dim_product` | 397 | one product version (some products have several keys after cost or price changes) |
| `dim_customer` | 18,484 | one internet customer |
| `dim_reseller` | 701 | one reseller store |
| `dim_territory` | 11 | one sales territory |

### `fact_sales` columns
| Column | Meaning |
|---|---|
| `sales_order_line_key` | unique line id |
| `sales_order` | order id (one order has many lines) |
| `channel` | `Internet` (direct to customer) or `Reseller` (bike shops, warehouses) |
| `order_date`, `due_date`, `ship_date` | dates; `ship_date` is empty for the last week of orders |
| `ship_days` | ship_date minus order_date (always 7 in this dataset) |
| `product_key`, `customer_key`, `reseller_key`, `territory_key` | foreign keys; `customer_key` is empty on reseller lines and `reseller_key` on internet lines |
| `quantity`, `unit_price` | units and price per unit |
| `extended_amount` | unit_price x quantity (before discount) |
| `discount_amount` | extended_amount minus sales_amount (derived: the source's discount % column is always 0) |
| `sales_amount` | revenue for the line |
| `product_standard_cost`, `total_product_cost` | cost per unit and for the line |
| `gross_profit` | sales_amount minus total_product_cost (derived) |
