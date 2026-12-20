# AI Prompt Library

## D1. Prompt for Festive Multipliers (R2, R3, R4)

### Task
Write a Python function `festive_multipliers(origin)` using `pandas` that computes the historical festive uplift multiplier for every `(category, festival_label)` pair up to and including a given `origin` week (`week_no <= origin`).

### Context
We are forecasting SKU-level weekly demand for a Zepto Mumbai dark-store cluster. We have two cleaned CSV tables:

1. `data/weekly_demand.csv`:
   - `sku_id` (string): unique SKU identifier (e.g., `SKU001`)
   - `week_no` (integer): sequential week number starting at `1`
   - `week_start` (string, `YYYY-MM-DD`): Monday start date of the week
   - `is_festive_week` (integer): `1` if festive week, `0` if non-festive week
   - `festival_label` (string or `NaN`): festival name when `is_festive_week == 1`, `NaN` otherwise
   - `weekly_units` (float): weekly demand (`7 * average of non-blank daily units_sold`)
   - `price_inr` (integer): fixed selling price in INR

2. `data/sku_master.csv`:
   - `sku_id` (string): unique SKU identifier
   - `sku_name` (string): product name
   - `category` (string): product category
   - `launch_date` (string, `YYYY-MM-DD`): SKU launch date

### Constraints
- **Use only the columns listed** above.
- **List assumptions instead of guessing** if any edge case is unclear.
- Follow these exact rules:
  - **R2 (Baseline):** For any SKU and week `W`, the baseline is the mean `weekly_units` of its non-festive weeks (`is_festive_week == 0`) in weeks `W - 12` to `W - 1`. A SKU qualifies only if it has at least `4` such non-festive weeks; otherwise exclude it (cold-start SKU).
  - **R3 (Festive ratio):** For each festive week `W` (`is_festive_week == 1`) of a qualifying SKU, `ratio = weekly_units / baseline`.
  - **R4 (Multiplier):** For a given `origin`, the multiplier for each `(category, festival_label)` pair is the mean R3 ratio across all qualifying SKUs in that category and all festive weeks with that label where `week_no <= origin`.
- **No future data leakage:** Never use any row with `week_no > origin`.
- Filter non-festive weeks using `is_festive_week == 0` (not `festival_label == ""`, because blanks are `NaN` in pandas).
- Keep code simple, use `snake_case`, and include a docstring.

### Format
Return:
1. A short bulleted list of any assumptions made.
2. One clean Python code block containing `baseline(weekly_df, sku_id, week_no)` and `festive_multipliers(origin)` returning a dictionary keyed by `(category, festival_label)`.

---

## D3. Reusable Prompt Library Entry

* **Name:** Category Festive Uplift Audit & SQL/Python Generator
* **Use When:** Writing or reviewing a SQL query or pandas script that calculates festive-week uplift against a rolling non-festive baseline.
* **Inputs:**
  * `{table_name}` (e.g., `weekly_demand`)
  * `{join_table}` (e.g., `sku_master`)
  * `{target_festival}` (e.g., `Diwali`)
  * `{target_year}` (e.g., `2024`)
  * `{baseline_window_weeks}` (e.g., `12`)
  * `{origin_week}` (e.g., `144`)
* **Prompt:**
  > **Task:** Compute the `{target_festival}` (`{target_year}`) uplift by category using `{table_name}` joined to `{join_table}`.
  > **Context:** Use `{table_name}` (cleaned weekly demand, R1) and `{join_table}` (`sku_id`, `category`). Look up the exact `week_no` for `{target_festival}` in `{target_year}` from `calendar` rather than hardcoding it.
  > **Constraints:** Use only the columns listed. List assumptions instead of guessing. Exclude festive weeks from the `{baseline_window_weeks}`-week baseline using `is_festive_week = 0`. Use only weeks `<= {origin_week}`. Do not query raw uncleaned daily tables.
  > **Format:** Return a single SQL query (SQLite) with CTEs and a brief list of assumptions.
* **Check Before Sending:**
  1. **Verify target `week_no` in `calendar`:** Confirm the exact `week_no` for `{target_festival}` in `{target_year}` (e.g., 2024 Diwali is week `96`, not `95`), and confirm the baseline window is `W - 12` to `W - 1` (`84` to `95`).
  2. **Confirm `is_festive_week = 0` filter:** Ensure the baseline CTE explicitly excludes festive weeks using `is_festive_week = 0` (never `festival_label = ''`).
  3. **Use cleaned tables only:** Confirm the query reads from `weekly_demand` (or `clean_daily_sales`), never `raw_daily_sales`, so duplicate rows and entry errors (`units_sold > 1,000`) are excluded.
  4. **Check join key integrity:** Confirm `sku_id` is stripped and uppercased so `INNER JOIN sku_master` does not silently drop rows.
  5. **Verify weekly aggregation (R1):** Confirm weekly demand uses `weekly_units` (`7 * AVG(units_sold)` per SKU) rather than raw `SUM(units_sold)`, which treats blank days as `0`.
* **Last Updated:** 2026-12-21
