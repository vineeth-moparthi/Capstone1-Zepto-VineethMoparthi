# Zepto Demand Forecasting Pipeline

End-to-end demand forecasting, backtesting, and cold-start SKU estimation pipeline built with Python (`pandas`) and SQLite.

## Repository Structure

```text
Capstone-Zepto-VineethMoparthi/
├── README.md
├── AI_LOG.md                        # AI-use log & validation note (or under docs/)
├── Zepto.ipynb                      # Google Colab notebook for full workflow
├── generate_data.py                 # Synthetic daily sales & master data generator
├── clean_data.py                    # Daily sales cleaning & data-quality logging
├── run_sql.py                       # Executes SQLite demand & ranking queries
├── forecast.py                      # Generates next-4-week SKU demand forecasts
├── backtest.py                      # Evaluates forecast accuracy via backtesting
├── cold_start.py                    # Cold-start demand estimation for new SKUs
├── data/
│   ├── raw_daily_sales.csv          # Raw daily sales transactions
│   ├── sku_master.csv               # SKU catalog & category metadata
│   ├── calendar.csv                 # Date, week, and calendar attributes
│   ├── clean_daily_sales.csv        # Cleaned daily sales output from clean_data.py
│   └── weekly_demand.csv            # Aggregated weekly demand dataset
├── sql/
│   ├── 01_weekly_demand.sql         # Weekly demand aggregation query
│   ├── 02_rank_forecast.sql         # Forecast ranking & prioritization query
│   ├── 03_cold_start.sql            # Cold-start SKU benchmark query
│   ├── draft_raw.sql                # Initial unedited SQL draft
│   └── draft_fixed.sql              # Audited and corrected SQL query
├── outputs/
│   ├── forecast_next4w.csv          # Next-4-week demand forecast output
│   ├── backtest.csv                 # Historical backtest metrics & errors
│   └── forecast_cold_start.csv      # Cold-start SKU forecast output
├── docs/
│   ├── decision_memo.md             # Executive decision memo & recommendations
│   └── execution_flow.md            # Step-by-step pipeline execution & progress log
└── ai/
    ├── draft_audit.md               # Audit of AI-generated drafts & SQL fixes
    └── prompt_library.md            # Prompts used across the forecasting workflow
```

# Zepto SKU-Level Demand Forecasting — Execution Flow

This document traces the complete, reproducible execution pipeline from raw synthetic data generation through forecasting, backtesting, AI SQL auditing, cold-start extension, and final decision-memo verification.

> **Note:** Generated CSV files (`data/*.csv` and `outputs/*.csv`) are stored directly in their respective folders and are referenced below by path rather than printed inline.
---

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
  4332
  33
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
  Saved outputs/forecast_next4w.csv (120 rows)

  === B2: Cluster Forecast by Week (Origin 144) ===
  Week 145 (2025-10-06, Non-festive): 17,603.72 units | INR 6,908,890.53
  Week 146 (2025-10-13, Diwali run-up): 23,751.00 units | INR 9,592,994.64
  Week 147 (2025-10-20, Diwali): 29,851.66 units | INR 12,222,899.34
  Week 148 (2025-10-27, Post-Diwali): 16,500.83 units | INR 6,245,978.73
  
  === Cold-Start SKUs Left Out (< 4 non-festive weeks) ===
  - SKU031: Dark Chocolate Gift Box (Sweets, launched 2025-09-08)
  - SKU032: Sugar-Free Mithai Box (Sweets, launched 2025-09-08)
  - SKU033: Eco Clay Diya Set (Diyas & Decor, launched 2025-09-08)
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
  === C1: Saved outputs/backtest.csv (360 rows) ===

  === C2: Overall MAPE (%) ===
   model_mape  no_uplift_mape
         8.81           16.22
  
  === C2: Festive vs Non-Festive MAPE (%) ===
    week_type  ape_model  ape_no_uplift
  Non-festive       7.69           7.69
      Festive      10.39          28.17
  
  === C2: MAPE by Category (%) ===
       category  ape_model  ape_no_uplift
         Sweets       7.92          22.10
      Beverages       7.93          11.05
        Staples       8.17           9.21
         Snacks       8.70          16.27
  Diyas & Decor      10.07          20.11
     Dry Fruits      10.10          18.59
  
  === C3: Relative Error & Accuracy Band ===
  Mean relative error (mu): 0.0192
  Std dev of relative error (s): 0.1115
  Within mu +/- 1s: 66.94% (empirical rule: 68%)
  Within mu +/- 2s: 96.94% (empirical rule: 95%)
  Backtest actuals inside 95% band: 96.67%
  
  Updated outputs/forecast_next4w.csv with lower_units and upper_units.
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
   category  diwali_week_units  base_units  uplift
    Beverages             3415.0      3036.0    1.12
  Diyas & Decor             1905.0      1280.0    1.49
     Dry Fruits             1953.0      1192.0    1.64
         Snacks             4829.0      3545.0    1.36
        Staples             4112.0      4034.0    1.02
         Sweets             2362.0      1600.0    1.48
  ```
* **Console Output — Corrected Query (`sql/draft_fixed.sql`):**
  ```text
  category  diwali_week_units  base_units  uplift
    Beverages             3970.0      3383.0    1.17
  Diyas & Decor             3033.0       942.0    3.22
     Dry Fruits             2689.0      1184.0    2.27
         Snacks             6813.0      3683.0    1.85
        Staples             5162.0      4060.0    1.27
         Sweets             3670.0      1493.0    2.46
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
  sku_id                sku_name      category  non_festive_weeks
  SKU031 Dark Chocolate Gift Box        Sweets                  2
  SKU032   Sugar-Free Mithai Box        Sweets                  2
  SKU033       Eco Clay Diya Set Diyas & Decor                  2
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
  === C1: Saved outputs/backtest.csv (360 rows) ===

  === C2: Overall MAPE (%) ===
   model_mape  no_uplift_mape
         8.81           16.22
  
  === C2: Festive vs Non-Festive MAPE (%) ===
    week_type  ape_model  ape_no_uplift
  Non-festive       7.69           7.69
      Festive      10.39          28.17
  
  === C2: MAPE by Category (%) ===
       category  ape_model  ape_no_uplift
         Sweets       7.92          22.10
      Beverages       7.93          11.05
        Staples       8.17           9.21
         Snacks       8.70          16.27
  Diyas & Decor      10.07          20.11
     Dry Fruits      10.10          18.59
  
  === C3: Relative Error & Accuracy Band ===
  Mean relative error (mu): 0.0192
  Std dev of relative error (s): 0.1115
  Within mu +/- 1s: 66.94% (empirical rule: 68%)
  Within mu +/- 2s: 96.94% (empirical rule: 95%)
  Backtest actuals inside 95% band: 96.67%
  
  Updated outputs/forecast_next4w.csv with lower_units and upper_units.
  === E3(b): Saved outputs/forecast_cold_start.csv (12 rows) ===
  Cold-start 4-week total value: INR 4,043,766.29
  
  === E3(c): Navratri Weeks 143-144 Reality Check ===
  sku_id  week_no festival_label  actual_units  predicted_units  ape_pct
  SKU031      143       Navratri         886.0           764.78    13.68
  SKU031      144       Navratri         718.0           764.78     6.51
  SKU032      143       Navratri         804.0           630.66    21.56
  SKU032      144       Navratri         791.0           630.66    20.27
  SKU033      143       Navratri         409.0           337.40    17.51
  SKU033      144       Navratri         370.0           337.40     8.81
  
  === E3(d): Baseline 95% Intervals (1.96 * SD / sqrt(n)) ===
  sku_id  n_weeks  baseline_units  sample_sd  ci_lower  ci_upper
  SKU031        2           613.0      59.40    530.68    695.32
  SKU032        2           505.5      84.15    388.88    622.12
  SKU033        2           304.5      43.13    244.72    364.28
  ```

---

## Model Card (Part E2)

### Scope & Data
* **What is forecast:** Weekly SKU-level demand (`forecast_units`, `value_inr`, and 95% bands) for 30 qualifying SKUs in a Zepto Mumbai dark-store cluster across weeks 145–148 (origin 144, ending `2025-10-05`), plus a separate cold-start extension for `SKU031`–`SKU033`.
* **Data & period:** Synthetic daily sales (`raw_daily_sales.csv`, cleaned to `30,324` rows), `sku_master.csv` (33 SKUs, 6 categories), and `calendar.csv` covering 148 weeks (`2023-01-02` to `2025-11-02`).

### Method (5 Lines)
1. Clean daily sales (drop duplicates, normalize `sku_id`, parse `price_inr`, blank `units_sold > 1,000`, keep blanks as `NaN`).
2. Aggregate to weekly demand per SKU as `7 * AVG(units_sold)` over non-blank days (R1).
3. Compute each SKU's baseline as the mean `weekly_units` of non-festive weeks in `W-12` to `W-1`, requiring at least 4 weeks (R2).
4. Compute category-festival multipliers as the mean `weekly_units / baseline` ratio across prior festive weeks `<= origin` (R3–R4).
5. Multiply baseline by the category multiplier for festive weeks (`1.0` otherwise) and attach 95% relative-error bands (R5).

### Accuracy Bounds (Backtest: Origins 94, 113, 134)
* **C2 MAPE:** Overall `[model_mape]%` vs `[no_uplift_mape]%` (no-uplift); Festive `[fest_model_mape]%` vs `[fest_no_uplift_mape]%`; Non-festive `[nonfest_model_mape]%` vs `[nonfest_no_uplift_mape]%`.
* **C3 Band:** Mean relative error $\mu =$ `[mu]`, SD $s =$ `[s]`; `[within_1s]%` within $\mu \pm 1s$ (68% rule), `[within_2s]%` within $\mu \pm 2s$ (95% rule); `[coverage]%` of backtest actuals inside the 95% band.

### Drift Risks & Re-Fit Triggers
1. **Festive uplift shift:** Watch rolling festive-week MAPE; re-fit if festive MAPE exceeds `1.5x` the backtest festive MAPE.
2. **Baseline level shift:** Watch latest 4-week non-festive MAPE; re-fit if it exceeds `1.5x` the backtest non-festive MAPE.
3. **Systematic bias:** Watch rolling 4-week mean relative error ($\mu$); re-fit if $|\mu| > 0.10$ for two consecutive origins.

### Limitations
1. The dataset is **synthetic** and does not capture real-world supply disruptions.
2. Each festival has only **two or three past occurrences**, making category multipliers sensitive to single-year anomalies.
3. The data excludes **promotions, stockouts, weather, and competitor pricing**, so unexplained demand swings remain cause unknown.

