-- Q: Internet vs Reseller: who brings the revenue and who brings the profit?
SELECT
    channel,
    COUNT(DISTINCT sales_order)                            AS orders,
    ROUND(SUM(sales_amount), 2)                            AS revenue,
    ROUND(SUM(gross_profit), 2)                            AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2)  AS margin_pct,
    ROUND(SUM(sales_amount) * 100.0 / SUM(SUM(sales_amount)) OVER (), 2) AS revenue_share_pct,
    ROUND(SUM(gross_profit) * 100.0 / SUM(SUM(gross_profit)) OVER (), 2) AS profit_share_pct,
    ROUND(SUM(sales_amount) / COUNT(DISTINCT sales_order), 2)            AS avg_order_value,
    ROUND(SUM(discount_amount), 2)                         AS discount_given
FROM v_sales
GROUP BY channel
ORDER BY revenue DESC;
