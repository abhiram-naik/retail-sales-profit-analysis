-- Q: Which territories drive revenue and profit, and how fast are they growing?
WITH by_year AS (
    SELECT territory_group, country, region, fiscal_year,
           SUM(sales_amount) AS revenue, SUM(gross_profit) AS gross_profit
    FROM v_sales
    GROUP BY ALL
)
SELECT
    territory_group,
    country,
    region,
    ROUND(SUM(revenue), 2)                                          AS revenue,
    ROUND(SUM(gross_profit), 2)                                     AS gross_profit,
    ROUND(SUM(gross_profit) / SUM(revenue) * 100, 2)                AS margin_pct,
    ROUND(SUM(revenue) FILTER (WHERE fiscal_year = 'FY2019'), 2)    AS revenue_fy2019,
    ROUND(SUM(revenue) FILTER (WHERE fiscal_year = 'FY2020'), 2)    AS revenue_fy2020,
    ROUND(SUM(revenue) FILTER (WHERE fiscal_year = 'FY2020')
        / SUM(revenue) FILTER (WHERE fiscal_year = 'FY2019') * 100 - 100, 1) AS growth_fy20_vs_fy19_pct
FROM by_year
GROUP BY territory_group, country, region
ORDER BY revenue DESC;
