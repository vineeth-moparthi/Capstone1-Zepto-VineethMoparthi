-- Part B3: Top 3 SKUs per category by 4-week forecast INR value and category share

WITH sku_totals AS (
    SELECT
        s.category,
        f.sku_id,
        s.sku_name,
        SUM(f.forecast_units) AS total_units,
        SUM(f.value_inr) AS sku_value_inr
    FROM forecast_next4w AS f
    INNER JOIN sku_master AS s
        ON f.sku_id = s.sku_id
    GROUP BY
        s.category,
        f.sku_id,
        s.sku_name
),
ranked AS (
    SELECT
        category,
        sku_id,
        sku_name,
        ROUND(total_units, 2) AS total_units,
        ROUND(sku_value_inr, 2) AS sku_value_inr,
        ROUND(
            100.0 * sku_value_inr / SUM(sku_value_inr) OVER (PARTITION BY category),
            2
        ) AS category_share_pct,
        RANK() OVER (
            PARTITION BY category
            ORDER BY sku_value_inr DESC
        ) AS category_rank
    FROM sku_totals
)
SELECT
    category,
    category_rank,
    sku_id,
    sku_name,
    total_units,
    sku_value_inr,
    category_share_pct
FROM ranked
WHERE category_rank <= 3
ORDER BY
    category,
    category_rank;
