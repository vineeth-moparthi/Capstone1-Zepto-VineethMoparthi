# Capstone1-Zepto-VineethMoparthi

## A1. Data Cleaning (`clean_data.py`)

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
