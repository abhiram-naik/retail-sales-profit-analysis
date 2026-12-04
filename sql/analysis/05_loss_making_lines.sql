-- Q: How many order lines are sold below cost, and where does that loss sit?
SELECT
    channel,
    category,
    subcategory,
    COUNT(*)                                                     AS lines,
    SUM(CASE WHEN gross_profit < 0 THEN 1 ELSE 0 END)            AS loss_lines,
    ROUND(AVG(CASE WHEN gross_profit < 0 THEN 1.0 ELSE 0 END) * 100, 2) AS loss_line_pct,
    ROUND(SUM(CASE WHEN gross_profit < 0 THEN gross_profit ELSE 0 END), 2) AS loss_amount
FROM v_sales
GROUP BY channel, category, subcategory
HAVING SUM(CASE WHEN gross_profit < 0 THEN 1 ELSE 0 END) > 0
ORDER BY loss_amount;
