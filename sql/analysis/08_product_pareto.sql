-- Q: Is profit concentrated in a few products? (Pareto / 80-20 check)
-- Some products appear under several product keys (the cost or price changed
-- over time), so we group by product name.
WITH product_profit AS (
    SELECT product_name, category, subcategory,
           SUM(sales_amount) AS revenue,
           SUM(gross_profit) AS gross_profit
    FROM v_sales
    GROUP BY ALL
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (ORDER BY gross_profit DESC) AS profit_rank,
           COUNT(*) OVER () AS product_count,
           SUM(gross_profit) OVER (ORDER BY gross_profit DESC
                                   ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
             / SUM(gross_profit) OVER () * 100 AS cumulative_profit_pct
    FROM product_profit
)
SELECT
    profit_rank,
    product_name,
    category,
    subcategory,
    ROUND(revenue, 2)               AS revenue,
    ROUND(gross_profit, 2)          AS gross_profit,
    ROUND(cumulative_profit_pct, 2) AS cumulative_profit_pct,
    ROUND(profit_rank * 100.0 / product_count, 2) AS cumulative_product_pct
FROM ranked
ORDER BY profit_rank;
