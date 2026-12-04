-- One wide view that joins the fact table to every dimension.
-- Most analysis queries start from here so the joins live in one place.
CREATE OR REPLACE VIEW v_sales AS
SELECT
    f.*,
    d.fiscal_year,
    d.fiscal_quarter,
    d.fiscal_month_number,
    d.month_start,
    p.product_name,
    p.model,
    p.subcategory,
    p.category,
    p.list_price,
    t.region,
    t.country,
    t.territory_group,
    r.business_type AS reseller_business_type,
    r.reseller_name
FROM fact_sales f
JOIN dim_date      d ON d.date = f.order_date
JOIN dim_product   p ON p.product_key = f.product_key
JOIN dim_territory t ON t.territory_key = f.territory_key
LEFT JOIN dim_reseller r ON r.reseller_key = f.reseller_key;
