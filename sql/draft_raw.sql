WITH wk AS (
    SELECT s.category, c.week_no, SUM(d.units_sold) AS units
    FROM raw_daily_sales d
    INNER JOIN sku_master s ON d.sku_id = s.sku_id
    INNER JOIN calendar c ON d.sale_date = c.date
    GROUP BY s.category, c.week_no
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 83 AND 94
    GROUP BY category
)
SELECT w.category, w.units AS diwali_week_units, ROUND(b.base_units, 0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 95
ORDER BY w.category
