-- Q: How do revenue and profit move month by month, and how do they compare
--    with the same month a year earlier (YoY)?
-- The reseller channel has months with no orders, so YoY is computed with a
-- date join (month - 12 months), not LAG(12), which would skip to the wrong month.
WITH monthly AS (
    SELECT
        month_start,
        channel,
        SUM(sales_amount) AS revenue,
        SUM(gross_profit) AS gross_profit
    FROM v_sales
    GROUP BY month_start, channel
)
SELECT
    m.month_start,
    m.channel,
    ROUND(m.revenue, 2)      AS revenue,
    ROUND(m.gross_profit, 2) AS gross_profit,
    ROUND(m.gross_profit / m.revenue * 100, 2) AS margin_pct,
    ROUND(m.revenue / prev.revenue * 100 - 100, 1) AS revenue_yoy_pct
FROM monthly m
LEFT JOIN monthly prev
       ON prev.channel = m.channel
      AND prev.month_start = m.month_start - INTERVAL 12 MONTH
ORDER BY m.month_start, m.channel;
