-- Q: Among resellers, which business type is most valuable?
SELECT
    reseller_business_type,
    COUNT(DISTINCT reseller_key)                            AS active_resellers,
    COUNT(DISTINCT sales_order)                             AS orders,
    ROUND(SUM(sales_amount), 2)                             AS revenue,
    ROUND(SUM(gross_profit), 2)                             AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2)   AS margin_pct,
    ROUND(SUM(sales_amount) / COUNT(DISTINCT reseller_key), 2) AS revenue_per_reseller,
    ROUND(SUM(discount_amount), 2)                          AS discount_given
FROM v_sales
WHERE channel = 'Reseller'
GROUP BY reseller_business_type
ORDER BY revenue DESC;
