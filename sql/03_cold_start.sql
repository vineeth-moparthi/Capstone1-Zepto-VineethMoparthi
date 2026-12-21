-- Part E3(a): List SKUs with fewer than 4 non-festive weeks in weeks 133 to 144

SELECT
    s.sku_id,
    s.sku_name,
    s.category,
    COUNT(w.week_no) AS non_festive_weeks
FROM sku_master AS s
LEFT JOIN weekly_demand AS w
    ON s.sku_id = w.sku_id
    AND w.week_no BETWEEN 133 AND 144
    AND w.is_festive_week = 0
GROUP BY
    s.sku_id,
    s.sku_name,
    s.category
HAVING COUNT(w.week_no) < 4
ORDER BY s.sku_id;
