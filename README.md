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
```
## B3. Top 3 SKUs per Category by 4-Week Forecast Value (`sql/02_rank_forecast.sql`)

Top 3 SKUs in each category ranked by 4-week forecast INR value (weeks 145–148), along with each SKU's percentage share of its category total.

### Run Output (`python run_sql.py sql/02_rank_forecast.sql`)
```text
     category  category_rank sku_id             sku_name  total_units  sku_value_inr  category_share_pct
    Beverages              1 SKU025   Rose Sharbat 750ml      3881.55     1009204.84               30.52
    Beverages              2 SKU024  Coconut Water 200ml      2607.24      860388.74               26.02
    Beverages              3 SKU022   Filter Coffee 250g      4907.62      760680.77               23.00
Diyas & Decor              1 SKU012   Rangoli Colour Set      2230.56     1070670.31               37.12
Diyas & Decor              2 SKU011 Clay Diya Pack of 12      1641.46      878182.87               30.45
Diyas & Decor              3 SKU015  Torana Door Hanging      1617.23      363876.34               12.62
   Dry Fruits              1 SKU006         Almonds 500g      1811.93     1938768.08               24.49
   Dry Fruits              2 SKU007         Cashews 500g      1830.24     1894293.35               23.93
   Dry Fruits              3 SKU008         Raisins 500g      1749.08     1609152.36               20.33
       Snacks              1 SKU016     Namkeen Mix 400g      6053.98     1119986.18               36.65
       Snacks              2 SKU020  Masala Peanuts 200g      3286.56      591581.14               19.36
       Snacks              3 SKU018          Chakli 250g      4530.72      475725.02               15.57
      Staples              1 SKU029            Sugar 1kg      5475.38     3449487.32               28.42
      Staples              2 SKU026     Sunflower Oil 1L      3447.43     2982037.90               24.57
      Staples              3 SKU030           Ghee 500ml      4818.30     2794611.31               23.03
       Sweets              1 SKU005     Rasgulla Tin 1kg      2344.56     1582578.82               27.90
       Sweets              2 SKU004 Motichoor Ladoo 500g      2830.26     1273620.09               22.46
       Sweets              3 SKU002      Soan Papdi 500g      1520.09     1254076.05               22.11

       # Zepto SKU-Level Demand Forecasting — Execution Flow

This document traces the complete, reproducible execution pipeline from raw synthetic data generation through forecasting, backtesting, AI SQL auditing, cold-start extension, and final decision-memo verification.

> **Note:** Generated CSV files (`data/*.csv` and `outputs/*.csv`) are stored directly in their respective folders and are referenced below by path rather than printed inline.
---
```
## Step 1: Generate Synthetic Data
* **Script:** `generate_data.py`
* **Command:**
  ```bash
  python generate_data.py
  ```
* **Purpose:** Generates the 33-SKU master table (30 core SKUs + 3 cold-start SKUs), the 148-week calendar (`2023-01-02` to `2025-11-02`), and synthetic daily sales with injected data-quality issues (duplicates, malformed `sku_id`s, price prefixes, entry errors `> 1,000`, and unrecorded blanks).
* **Files Generated:** `data/sku_master.csv`, `data/calendar.csv`, `data/raw_daily_sales.csv`

---

## Step 2: Clean Raw Daily Sales (Part A1)
* **Script:** `clean_data.py`
* **Command:**
  ```bash
  python clean_data.py
  ```
* **Purpose:** Applies the 5 cleaning rules in order: (1) drop exact duplicates, (2) strip/uppercase `sku_id`, (3) parse `selling_price` to integer `price_inr`, (4) blank `units_sold > 1,000`, and (5) preserve all other blanks as `NaN`.
* **File Generated:** `data/clean_daily_sales.csv`
* **Console Output:**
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
  ```

---

## Step 3: Weekly Demand Aggregation — R1 (Part A2)
* **Script:** `sql/01_weekly_demand.sql` via `run_sql.py`
* **Command:**
  ```bash
  python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
  ```
* **Purpose:** Joins `clean_daily_sales` to `calendar` and aggregates weekly demand per SKU using R1 (`7.0 * AVG(units_sold)` so blank days are not treated as zero).
* **File Generated:** `data/weekly_demand.csv`
* **Verification Output (`len(df)` and `df.sku_id.nunique()`):**
  ```text
  [Paste weekly_demand.csv row count and unique SKU count verification here]
  ```

---

## Step 4: 4-Week Festive-Uplift Forecast — R2, R4, R5 (Parts B1 & B2)
* **Script:** `forecast.py`
* **Command:**
  ```bash
  python forecast.py
  ```
* **Purpose:** Computes 12-week non-festive baselines (`baseline`), historical category-festival multipliers (`festive_multipliers(144)`), and the 4-week forecast for weeks 145–148 (`make_forecast(144)`). Prints weekly cluster totals and identifies cold-start SKUs excluded by the `< 4` non-festive weeks rule.
* **File Generated:** `outputs/forecast_next4w.csv`
* **Console Output (Cluster Forecast by Week & Cold-Start SKUs Left Out):**
  ```text
  [Paste B2 weekly cluster totals and excluded cold-start SKUs from forecast.py here]
  ```

---

## Step 5: Rank Top 3 SKUs per Category (Part B3)
* **Script:** `sql/02_rank_forecast.sql` via `run_sql.py`
* **Command:**
  ```bash
  python run_sql.py sql/02_rank_forecast.sql
  ```
* **Purpose:** Uses CTEs and window functions (`RANK()` and `SUM() OVER (PARTITION BY category)`) to return the top 3 SKUs in each category by 4-week forecast INR value and their percentage share of category value.
* **Console Output:**
  ```text
  [Paste 18-row top-3-per-category ranking table from 02_rank_forecast.sql here]
  ```

---

## Step 6: Backtest, MAPE Tables & Accuracy Bands (Parts C1, C2 & C3)
* **Script:** `backtest.py`
* **Command:**
  ```bash
  python backtest.py
  ```
* **Purpose:** Runs `make_forecast` at origins `94`, `113`, and `134` (360 rows), compares model APE against the no-uplift baseline, computes relative-error band parameters ($\mu$, $s$, empirical rule checks, and 95% coverage), and appends `lower_units` and `upper_units` to `outputs/forecast_next4w.csv`.
* **Files Generated / Updated:** `outputs/backtest.csv`, `outputs/forecast_next4w.csv`
* **Console Output (C2 MAPE Tables & C3 Accuracy Band Metrics):**
  ```text
  [Paste C2 overall/festive/category MAPE tables and C3 relative-error band output here]
  ```

---

## Step 7: AI Draft SQL Audit (Part D2)
* **Scripts:** `sql/draft_raw.sql` and `sql/draft_fixed.sql` via `run_sql.py`
* **Commands:**
  ```bash
  python run_sql.py sql/draft_raw.sql
  python run_sql.py sql/draft_fixed.sql
  ```
* **Purpose:** Runs the supplied uncleaned AI draft query against `raw_daily_sales` (week 95, festive weeks included in baseline) and compares it against the corrected query on `weekly_demand` (week 96 Diwali, `is_festive_week = 0` in baseline window 84–95).
* **Console Output — Raw Draft (`sql/draft_raw.sql`):**
  ```text
  [Paste draft_raw.sql uplift table here]
  ```
* **Console Output — Corrected Query (`sql/draft_fixed.sql`):**
  ```text
  [Paste draft_fixed.sql uplift table here]
  ```

---

## Step 8: Cold-Start SKU Identification (Part E3a)
* **Script:** `sql/03_cold_start.sql` via `run_sql.py`
* **Command:**
  ```bash
  python run_sql.py sql/03_cold_start.sql
  ```
* **Purpose:** Lists every SKU with fewer than 4 non-festive weeks in weeks 133–144 along with its non-festive week count.
* **Console Output:**
  ```text
  [Paste 03_cold_start.sql output table here]
  ```

---

## Step 9: Cold-Start Forecast, Navratri Reality Check & Intervals (Parts E3b, c, d)
* **Script:** `cold_start.py`
* **Command:**
  ```bash
  python cold_start.py
  ```
* **Purpose:** Forecasts weeks 145–148 for `SKU031`–`SKU033` using their own non-festive weeks and Part B's category multipliers, runs a reality check on Navratri weeks 143–144, and computes baseline 95% confidence intervals (`1.96 * SD / sqrt(n)`).
* **File Generated:** `outputs/forecast_cold_start.csv`
* **Console Output (Cold-Start Total, E3c Reality Check & E3d Confidence Intervals):**
  ```text
  [Paste cold_start.py console output here]
  ```

---

## Step 10: Decision Memo Summary Verification (Part E1)
* **Purpose:** Aggregates final figures directly from `outputs/forecast_next4w.csv`, `outputs/forecast_cold_start.csv`, `data/sku_master.csv`, and `outputs/backtest.csv` to verify every number reported in `docs/decision_memo.md`.
* **Console Output (Cluster Totals, Weekly Totals, Top 5 SKUs, Cold-Start Total & Overall MAPE):**
  ```text
  [Paste Step 10 summary verification output here]
  ```
