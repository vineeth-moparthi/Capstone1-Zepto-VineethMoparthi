"""Part E3: Cold-start forecast, Navratri reality check, and confidence intervals."""

import os
import numpy as np
import pandas as pd
from forecast import festive_multipliers
from backtest import ape


def run_cold_start():
    """Generate outputs/forecast_cold_start.csv and print E3(c) and E3(d) diagnostics."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    skus = pd.read_csv("data/sku_master.csv")
    calendar = pd.read_csv("data/calendar.csv")

    history = weekly[weekly["week_no"] <= 144]
    prices = history.groupby("sku_id")["price_inr"].first().to_dict()
    multipliers = festive_multipliers(144)

    # Identify cold-start SKUs (< 4 non-festive weeks in 133..144)
    window = history[
        (history["week_no"].between(133, 144)) & (history["is_festive_week"] == 0)
    ]
    counts = window.groupby("sku_id")["week_no"].count()
    cold_skus = skus[skus["sku_id"].map(counts).fillna(0) < 4].copy()

    # Future weeks 145..148
    future_weeks = (
        calendar[calendar["week_no"].between(145, 148)]
        .drop_duplicates(subset=["week_no"])
        .sort_values("week_no")
    )

    fc_rows = []
    ci_rows = []
    check_rows = []

    for _, sku in cold_skus.iterrows():
        sku_id = sku["sku_id"]
        cat = sku["category"]
        sku_nf = window[window["sku_id"] == sku_id]["weekly_units"]

        n_weeks = len(sku_nf)
        base = sku_nf.mean()
        sd = sku_nf.std(ddof=1)  # sample standard deviation (n - 1)
        margin = 1.96 * (sd / np.sqrt(n_weeks))
        price = int(prices[sku_id])

        # E3(d) interval
        ci_rows.append({
            "sku_id": sku_id,
            "n_weeks": n_weeks,
            "baseline_units": round(base, 2),
            "sample_sd": round(sd, 2),
            "ci_lower": round(base - margin, 2),
            "ci_upper": round(base + margin, 2),
        })

        # E3(b) 4-week forecast
        for _, wk in future_weeks.iterrows():
            if wk["is_festive_week"] == 1:
                mult = multipliers.get((cat, wk["festival_label"]), 1.0)
            else:
                mult = 1.0

            fc_units = base * mult
            fc_rows.append({
                "sku_id": sku_id,
                "week_no": int(wk["week_no"]),
                "festival_label": wk["festival_label"],
                "n_weeks": n_weeks,
                "baseline_units": round(base, 2),
                "multiplier": round(mult, 4),
                "forecast_units": round(fc_units, 2),
                "price_inr": price,
                "value_inr": round(fc_units * price, 2),
            })

        # E3(c) Reality check on Navratri weeks 143 and 144
        nav_weeks = history[
            (history["sku_id"] == sku_id) & (history["week_no"].isin([143, 144]))
        ]
        for _, nw in nav_weeks.iterrows():
            nav_mult = multipliers.get((cat, nw["festival_label"]), 1.0)
            pred = base * nav_mult
            actual = nw["weekly_units"]
            check_rows.append({
                "sku_id": sku_id,
                "week_no": int(nw["week_no"]),
                "festival_label": nw["festival_label"],
                "actual_units": round(actual, 2),
                "predicted_units": round(pred, 2),
                "ape_pct": round(ape(actual, pred), 2),
            })

    os.makedirs("outputs", exist_ok=True)
    fc_df = pd.DataFrame(fc_rows)
    fc_df.to_csv("outputs/forecast_cold_start.csv", index=False)
    print(f"=== E3(b): Saved outputs/forecast_cold_start.csv ({len(fc_df)} rows) ===")
    print(f"Cold-start 4-week total value: INR {fc_df['value_inr'].sum():,.2f}\n")

    print("=== E3(c): Navratri Weeks 143-144 Reality Check ===")
    print(pd.DataFrame(check_rows).to_string(index=False))

    print("\n=== E3(d): Baseline 95% Intervals (1.96 * SD / sqrt(n)) ===")
    print(pd.DataFrame(ci_rows).to_string(index=False))


run_cold_start()
