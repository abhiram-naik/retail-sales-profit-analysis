-- Q: Do internet customers come back? Orders per customer and repeat rate.
WITH per_customer AS (
    SELECT customer_key,
           COUNT(DISTINCT sales_order) AS orders,
           SUM(sales_amount)           AS revenue
    FROM v_sales
    WHERE channel = 'Internet'
    GROUP BY customer_key
)
SELECT
    CASE WHEN orders = 1 THEN '1 order'
         WHEN orders = 2 THEN '2 orders'
         ELSE '3+ orders' END                                AS order_bucket,
    COUNT(*)                                                 AS customers,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)       AS customer_share_pct,
    ROUND(SUM(revenue), 2)                                   AS revenue,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct,
    ROUND(AVG(revenue), 2)                                   AS avg_revenue_per_customer
FROM per_customer
GROUP BY order_bucket
ORDER BY order_bucket;
