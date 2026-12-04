-- Q: How big is the business each fiscal year, and how profitable?
-- Fiscal year runs 1 July to 30 June (FY2020 = Jul 2019 - Jun 2020).
SELECT
    fiscal_year,
    COUNT(DISTINCT sales_order)                          AS orders,
    SUM(quantity)                                        AS units,
    ROUND(SUM(sales_amount), 2)                          AS revenue,
    ROUND(SUM(total_product_cost), 2)                    AS cost,
    ROUND(SUM(gross_profit), 2)                          AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2) AS margin_pct,
    ROUND(SUM(sales_amount) / COUNT(DISTINCT sales_order), 2) AS avg_order_value,
    MIN(order_date)                                      AS first_order,
    MAX(order_date)                                      AS last_order
FROM v_sales
GROUP BY fiscal_year
ORDER BY fiscal_year;
