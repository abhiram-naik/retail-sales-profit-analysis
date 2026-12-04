-- Q: How did the product mix change year to year in each channel?
--    (Explains why order count jumps while average order value falls.)
SELECT
    fiscal_year,
    channel,
    category,
    COUNT(DISTINCT sales_order)                            AS orders,
    SUM(quantity)                                          AS units,
    ROUND(SUM(sales_amount), 2)                            AS revenue,
    ROUND(SUM(gross_profit), 2)                            AS gross_profit
FROM v_sales
GROUP BY ALL
ORDER BY fiscal_year, channel, revenue DESC;
