-- Q: Why are margins so different between channels? Compare the price actually
--    charged with the list price and with the product's standard cost.
SELECT
    channel,
    category,
    ROUND(SUM(sales_amount) / SUM(quantity * list_price) * 100, 1)            AS price_as_pct_of_list,
    ROUND(SUM(total_product_cost) / SUM(quantity * list_price) * 100, 1)      AS cost_as_pct_of_list,
    ROUND(SUM(gross_profit) / SUM(sales_amount) * 100, 2)                     AS margin_pct,
    ROUND(SUM(sales_amount), 2)                                               AS revenue
FROM v_sales
GROUP BY channel, category
ORDER BY channel, revenue DESC;
