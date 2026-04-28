-- Cross-product, multi-domain query over Iceberg output ports via Trino.
-- No data is copied: Trino federates directly against each product's table.
-- Consumers pin versions in their own views; here we read current.

WITH revenue AS (
    SELECT order_date, SUM(net_amount) AS revenue
    FROM iceberg.sales.orders
    WHERE order_date >= DATE '2026-01-01'
    GROUP BY order_date
),
attributed AS (
    SELECT attribution_date, SUM(attributed_revenue) AS marketing_revenue
    FROM iceberg.marketing.campaign_attribution
    GROUP BY attribution_date
)
SELECT
    r.order_date,
    r.revenue,
    a.marketing_revenue,
    ROUND(100.0 * a.marketing_revenue / NULLIF(r.revenue, 0), 1) AS pct_marketing_influenced
FROM revenue r
LEFT JOIN attributed a ON a.attribution_date = r.order_date
ORDER BY r.order_date;
