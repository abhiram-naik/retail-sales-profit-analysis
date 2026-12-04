-- Q: How much revenue is given away as discount, and do discounted lines
--    earn less margin?
SELECT
    channel,
    CASE WHEN discount_amount > 0 THEN 'discounted' ELSE 'full price' END AS price_type,
    COUNT(*)                                                 AS lines,
    SUM(quantity)                                            AS units,
    ROUND(SUM(discount_amount), 2)                           AS discount_given,
    ROUND(SUM(discount_amount) / SUM(extended_amount) * 100, 2) AS avg_discount_pct,
    ROUND(SUM(sales_amount), 2)                              AS revenue,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2)    AS margin_pct
FROM v_sales
GROUP BY ALL
ORDER BY channel, price_type;
