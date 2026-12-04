-- Q: Which product categories and subcategories make (or lose) money, per channel?
SELECT
    category,
    subcategory,
    channel,
    SUM(quantity)                                           AS units,
    ROUND(SUM(sales_amount), 2)                             AS revenue,
    ROUND(SUM(gross_profit), 2)                             AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2)   AS margin_pct
FROM v_sales
GROUP BY category, subcategory, channel
ORDER BY gross_profit;
