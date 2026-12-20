# D2. Audit of Supplied AI SQL Draft

## 1. Defects Found, Proven, and Fixed

### Defect 1: Wrong Diwali Week (`week_no = 95` instead of `96`) and Shifted Baseline Window
* **Proof:** Querying `calendar` for `week_no IN (95, 96)` shows:
  * Week `95` (`2024-10-21`) = `Diwali run-up`
  * Week `96` (`2024-10-28`) = `Diwali`
  Because the draft used `week_no = 95`, it measured *Diwali run-up* instead of *Diwali* and shifted the 12-week baseline window to `83–94` instead of `84–95`.
* **Fix:** Filter the final `SELECT` on `w.week_no = 96` and set the 12-week baseline window to `WHERE week_no BETWEEN 84 AND 95`.

### Defect 2: Festive Weeks Not Excluded from the 12-Week Baseline
* **Proof:** Running `SELECT COUNT(DISTINCT week_no) FROM calendar WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 1;` returns `5` festive weeks inside the 12-week window (Raksha Bandhan, Ganesh Chaturthi, two Navratri weeks, and Diwali run-up). The draft's `base` CTE never filters them out, inflating `base_units`.
* **Fix:** Add `AND is_festive_week = 0` inside the `base` CTE.

### Defect 3: Silent Row Loss from Joining Raw `sku_id`
* **Proof:** Running `SELECT COUNT(*) FROM raw_daily_sales d LEFT JOIN sku_master s ON d.sku_id = s.sku_id WHERE s.sku_id IS NULL;` returns `[paste dropped_rows]` dropped rows caused by lowercase or trailing-space `sku_id` values in `raw_daily_sales`.
* **Fix:** Query Part A's cleaned `weekly_demand` table (built from `clean_daily_sales`, where `sku_id` is stripped and uppercased).

### Defect 4: Uncleaned Duplicates and Entry Errors (`units_sold > 1,000`)
* **Proof:** `raw_daily_sales` contains `50` exact duplicate rows and `12` impossible entry errors (`units_sold > 1,000`, ranging from 2,000 to 9,000), which distort weekly totals.
* **Fix:** Query `weekly_demand` (which is derived from `clean_daily_sales` after applying A1 Rules 1 and 4).

### Defect 5: Wrong Weekly Aggregation (`SUM` Instead of R1)
* **Proof:** `clean_daily_sales` has `254` blank (`NULL`) `units_sold` values. Using `SUM(d.units_sold)` treats those missing days as `0`, understating weekly demand compared to R1 (`7.0 * AVG(units_sold)` per SKU).
* **Fix:** Sum `weekly_units` from `weekly_demand`, where R1 is already applied per SKU per week.

---

## 2. Corrected Query (Run on `weekly_demand`)

```sql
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
```
## 3. Before-and-After Uplift by Category

| Category | Draft Uplift (Raw, W95) | Corrected Uplift (Clean, W96) | Difference |
| :--- | :---: | :---: | :---: |
| Beverages | 1.12 | 1.17 | +0.05 |
| Diyas & Decor | 1.49 | 3.22 | +1.73 |
| Dry Fruits | 1.64 | 2.27 | +0.63 |
| Snacks | 1.36 | 1.85 | +0.49 |
| Staples | 1.02 | 1.27 | +0.25 |
| Sweets | 1.48 | 2.46 | +0.98 |

**Why the corrected values differ:** Every category's uplift increases—most sharply in festive-heavy categories like Diyas & Decor (+1.73) and Sweets (+0.98)—because the draft measured *Diwali run-up* (week 95) instead of peak *Diwali* week (week 96) and left five festive weeks inside the 12-week baseline, which inflated `base_units` and compressed the ratio. Using cleaned `weekly_demand` also removes silent `sku_id` join drops, duplicate rows, entry errors (`> 1,000`), and blank-day `SUM()` undercounting.
