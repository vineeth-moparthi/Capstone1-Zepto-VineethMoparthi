# Capstone1-Zepto-VineethMoparthi

## A3. Data-Quality Log

### A1 Cleaning Rules Summary

| Rule | Cleaning Action | Rows / Values Affected | Verification Check |
| :--- | :--- | :--- | :--- |
| **Rule 1** | Drop exact duplicate rows | **50 rows** dropped (`30,374` → `30,324`) | `len(df)` equals `30,324` and `df.duplicated().sum() == 0`. |
| **Rule 2** | Strip spaces from `sku_id` and convert to uppercase | **63** malformed ID variants merged (`96` → `33` distinct `sku_id`s) | `df["sku_id"].nunique() == 33` (matching `sku_master.csv`). |
| **Rule 3** | Strip text (e.g., `"Rs. "`) from `selling_price` and cast to integer `price_inr` | **30,324 rows** standardized to integer `price_inr` | `df["price_inr"].dtype` is integer (`int64`), with `0` nulls and no non-numeric characters. |
| **Rule 4** | Set `units_sold > 1,000` (entry errors) to blank (`NaN`) | **12 values** blanked | `(df["units_sold"] > 1000).sum() == 0` and max `units_sold <= 1000`. |
| **Rule 5** | Keep all other blank `units_sold` values as blank (`NaN`) | **254 total blanks** preserved (`242` original unrecorded + `12` from Rule 4) | `df["units_sold"].isna().sum() == 254`; no blanks replaced with `0`. |

### Blank `units_sold` Questions

* **Do I need this column?**
  Yes. `units_sold` is the core demand metric required to compute `weekly_units` (R1), baselines (R2), festive multipliers (R3–R4), and the 4-week forecast (R5).
* **What does a blank mean?**
  A blank (`NaN`) means sales for that SKU on that day were either unrecorded or removed as an impossible entry error (`> 1,000` in Rule 4). It does **not** mean zero units were sold.
* **Would filling it invent information?**
  Yes. Filling blanks with `0` would invent zero-sale days that did not happen, artificially pulling down the weekly average (`R1`) and understating both baselines and forecasts. Leaving them blank allows SQLite's `AVG()` to ignore missing days and scale the observed days cleanly to a 7-day week.
