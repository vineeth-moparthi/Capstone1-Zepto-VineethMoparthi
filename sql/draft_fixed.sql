WITH wk AS (
    SELECT
        s.category,
        w.week_no,
        w.is_festive_week,
        SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT
        category,
        AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95
      AND is_festive_week = 0
    GROUP BY category
)
SELECT
    w.category,
    ROUND(w.units, 0) AS diwali_week_units,
    ROUND(b.base_units, 0) AS base_units,
    ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category;
