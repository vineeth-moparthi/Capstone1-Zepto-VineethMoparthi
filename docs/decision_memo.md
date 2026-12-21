The category lead needs to finalize 4-week purchase orders weekly so that the Mumbai dark-store cluster avoids Diwali stockouts without overstocking.

### Headline
For weeks 145–148 (origin 144), the 30 qualifying SKUs are forecast at 87,707.21 units (95% band: 70,224.74 to 108,557.99) worth INR 34,970,763.24 (band: INR 28,000,127.50 to INR 43,284,431.05), while the three cold-start SKUs (SKU031–SKU033) total INR 4,043,766.29 separately in `outputs/forecast_cold_start.csv`.

### Context
This forecast covers 30 established SKUs across six categories using a 12-week non-festive baseline and historical category festive multipliers. Across backtest origins 94, 113, and 134, the model achieved 8.81% overall MAPE compared with 16.22% for the no-uplift baseline.

### Insight
Demand peaks in week 147 (Diwali, 2025-10-20) at 29,851.66 units and INR 12,222,899.34—1.70x the unit volume and 1.77x the INR value of non-festive week 145 (17,603.72 units; INR 6,908,890.53). The five highest-value SKUs over the four weeks are:
- SKU029 (Sugar 1kg): INR 3,449,487.32
- SKU026 (Sunflower Oil 1L): INR 2,982,037.90
- SKU030 (Ghee 500ml): INR 2,794,611.31
- SKU006 (Almonds 500g): INR 1,938,768.08
- SKU007 (Cashews 500g): INR 1,894,293.35

Residual week-to-week variance outside festive lifts has cause unknown because promotions, stockouts, and competitor pricing are absent from the dataset.

### Recommendation
By Wednesday 2025-10-08 (ahead of week 146 Diwali run-up), the category lead should place replenishment orders for the top five SKUs and festive categories (Dry Fruits, Sweets, Diyas & Decor) toward the `upper_units` edge of the 95% band to prevent stockouts, while ordering remaining Staples and Beverages at `forecast_units`.
