# Capstone1-Zepto-VineethMoparthi

## A3. Data Cleaning (`clean_data.py`)

### Cleaning Rules Applied (in order)
1. **Rule 1:** Drop exact duplicate rows.
2. **Rule 2:** Strip spaces from `sku_id` and convert to uppercase.
3. **Rule 3:** Convert `selling_price` text (e.g., `"560"` or `"Rs. 560"`) into an integer column `price_inr`.
4. **Rule 4:** Set `units_sold` above `1,000` (entry errors) to blank (`NaN`).
5. **Rule 5:** Keep all other blank `units_sold` values as blank (`NaN`); do not fill with `0`.

### Run Output (`python clean_data.py`)
```text
Before Rule 1: 30374 rows, 96 SKUs
After Rule 1:  30324 rows, 96 SKUs

Before Rule 2: 30324 rows, 96 SKUs
After Rule 2:  30324 rows, 33 SKUs

Before Rule 3: 30324 rows, 33 SKUs
After Rule 3:  30324 rows, 33 SKUs

Before Rule 4: 30324 rows, 33 SKUs
After Rule 4:  30324 rows, 33 SKUs | Blanked: 12 

Before Rule 5: 30324 rows, 33 SKUs
After Rule 5:  30324 rows, 33 SKUs | Total blanks: 254 

Saved data/clean_daily_sales.csv

### Blank `units_sold` Questions

* **Do I need this column?**
  Yes. `units_sold` is the core demand metric required to compute `weekly_units` (R1), baselines (R2), festive multipliers (R3–R4), and the 4-week forecast (R5).
* **What does a blank mean?**
  A blank (`NaN`) means sales for that SKU on that day were either unrecorded or removed as an impossible entry error (`> 1,000` in Rule 4). It does **not** mean zero units were sold.
* **Would filling it invent information?**
  Yes. Filling blanks with `0` would invent zero-sale days that did not happen, artificially pulling down the weekly average (`R1`) and understating both baselines and forecasts. Leaving them blank allows SQLite's `AVG()` to ignore missing days and scale the observed days cleanly to a 7-day week.
