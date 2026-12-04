# Power BI dashboard: build guide

A `.pbix` file can only be made in Power BI Desktop (Windows), so this guide gives you
everything needed to build it in about 45 to 60 minutes: data model, every DAX measure,
the theme, and the exact visuals for each page.

Files used:
- `data/processed/*.csv`: the clean star schema produced by the Python pipeline
- `powerbi/measures.dax`: every measure, ready to paste
- `powerbi/theme.json`: colours and fonts

When you finish, save it as `powerbi/RetailSalesProfit.pbix`, take a screenshot of each
page into `powerbi/screenshots/`, and add them to the README.

---

## 1. Load the data

1. Open Power BI Desktop. **Home > Get data > Text/CSV**.
2. Load each of the six files in `data/processed/`: `fact_sales`, `dim_date`, `dim_product`,
   `dim_customer`, `dim_reseller`, `dim_territory`. Click **Transform data** for `fact_sales`
   the first time and check the types below, then **Close & Apply**.

| Table | Column | Type |
|---|---|---|
| fact_sales | order_date, due_date, ship_date | Date |
| fact_sales | sales_amount, extended_amount, discount_amount, total_product_cost, gross_profit, unit_price, product_standard_cost | Fixed decimal number |
| fact_sales | quantity, ship_days, product_key, customer_key, reseller_key, territory_key | Whole number |
| dim_date | date, month_start | Date |
| dim_product | standard_cost, list_price | Fixed decimal number |

`customer_key` is empty on reseller rows and `reseller_key` is empty on internet rows. That is expected.

## 2. Model (Model view)

Create these relationships. All are **many-to-one, single direction**, fact to dimension:

| From (many) | To (one) |
|---|---|
| fact_sales[order_date] | dim_date[date] |
| fact_sales[product_key] | dim_product[product_key] |
| fact_sales[territory_key] | dim_territory[territory_key] |
| fact_sales[customer_key] | dim_customer[customer_key] |
| fact_sales[reseller_key] | dim_reseller[reseller_key] |

Then:
- Select `dim_date` > **Table tools > Mark as date table** > column `date`.
- `dim_date[month_name]`: **Sort by column** `month_number`.
- Hide every `*_key` column in the fact table (right click > Hide in report view).
- **Home > Enter data**, name the table `_Measures`, load it, and add every measure from
  `measures.dax` (**Modeling > New measure**). Format: Revenue, Gross Profit, Avg Order Value
  as Currency with 0 decimals; every `%` measure as Percentage with 1 decimal.
- **View > Themes > Browse for themes** > `powerbi/theme.json`.

## 3. Pages

Canvas 1280 x 720. Leave a 16 px margin and 12 px gaps. Put the same slicer row on every page
(use **View > Sync slicers**): `dim_date[fiscal_year]` (tile), `fact_sales[channel]` (tile),
`dim_territory[territory_group]` (dropdown), `dim_product[category]` (dropdown).

### Page 1: Executive overview
Purpose: the headline story in one screen.

| Position | Visual | Fields | Notes |
|---|---|---|---|
| Row 1, 5 cards | Card (new) | Revenue, Gross Profit, Gross Margin %, Orders, Avg Order Value | Add Revenue YoY % as the reference label on the Revenue card |
| Row 2 left (2/3 width) | Line chart | X: dim_date[month_start], Y: Revenue, Legend: fact_sales[channel] | Title: "Monthly revenue by channel" |
| Row 2 right (1/3) | Clustered bar | Y: fact_sales[channel], X: Revenue Share %, Profit Share % | Title: "Share of revenue vs share of profit". Shows reseller = 73% of revenue but 4% of profit. Data labels on |
| Row 3 | Clustered column | X: dim_date[fiscal_year], Y: Revenue, Gross Profit | Data labels on |

### Page 2: Profitability (the key page)
Purpose: show where profit is lost and why.

| Position | Visual | Fields | Notes |
|---|---|---|---|
| Left half | Bar chart | Y: dim_product[subcategory], X: Gross Profit | Filter visual to channel = Reseller. Bar colour: **Conditional formatting > Field value > Profit Colour** (red loss, blue profit). Sort ascending |
| Top right | Clustered column | X: dim_product[category], Y: Price % of List, Cost % of List | Filter channel = Reseller. Title: "Reseller price vs cost (% of list)" |
| Bottom right | Matrix | Rows: category > subcategory, Columns: channel, Values: Revenue, Gross Margin %, Loss Line % | Conditional formatting background on Gross Margin % (diverging, red below 0, white at 0, blue above) |
| Card strip | Cards | Loss Lines, Loss Amount, Discount Given | |

### Page 3: Territory and resellers

| Position | Visual | Fields | Notes |
|---|---|---|---|
| Left | Filled map or Azure map | Location: dim_territory[country], Colour saturation: Gross Margin % | If maps are disabled in your tenant, use a bar chart instead |
| Right top | Bar chart | Y: dim_territory[region], X: Revenue, Tooltips: Gross Margin %, Revenue YoY % | Sort by Revenue |
| Right bottom | Table | dim_reseller[business_type], Revenue, Gross Profit, Gross Margin %, Discount Given | |

### Page 4: Products and customers

| Position | Visual | Fields | Notes |
|---|---|---|---|
| Left | Table, top 15 | dim_product[product_name], Revenue, Gross Profit, Gross Margin % | Visual filter: Top N = 15 by Gross Profit |
| Right top | Cards | Customers, Repeat Customer % | Filter channel = Internet |
| Right bottom | Two small column charts side by side | X: dim_date[fiscal_year]; Y: Orders in one, Avg Order Value in the other | Shows the FY2020 order spike with lower AOV (many small accessory orders). Two charts instead of one dual-axis chart, so each has its own honest scale |

## 4. Checks before you screenshot

Your Power BI numbers must match the Python pipeline (`reports/FINDINGS.md`) with no slicers applied:

| Check | Expected |
|---|---|
| Revenue | $109.81M |
| Gross Profit | $12.55M |
| Gross Margin % | 11.4% |
| Revenue, channel = Reseller | $80.45M |
| Gross Margin %, channel = Internet | 41.2% |
| Orders, FY2020 | 23,519 |

If a number differs, the usual cause is a wrong data type (text instead of decimal) or a
missing relationship.
