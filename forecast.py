"""Part B1 & B2: Festive-uplift demand forecast functions and origin-144 run."""

import os
import numpy as np
import pandas as pd


def baseline(weekly_df, sku_id, week_no):
    """Compute R2 baseline: mean weekly_units of non-festive weeks in W-12 to W-1.

    Returns NaN if the SKU has fewer than 4 non-festive weeks in that window.
    """
    window = weekly_df[
        (weekly_df["sku_id"] == sku_id)
        & (weekly_df["week_no"] >= week_no - 12)
        & (weekly_df["week_no"] <= week_no - 1)
        & (weekly_df["is_festive_week"] == 0)
    ]
    if len(window) < 4:
        return np.nan
    return window["weekly_units"].mean()


def festive_multipliers(origin):
    """Compute R3 & R4 multipliers per (category, festival_label) using weeks <= origin."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    sku_master = pd.read_csv("data/sku_master.csv")

    # Use only history up to and including the origin
    history = weekly[weekly["week_no"] <= origin].merge(
        sku_master[["sku_id", "category"]], on="sku_id", how="left"
    )

    festive_rows = history[history["is_festive_week"] == 1]
    ratios = []

    for row in festive_rows.itertuples(index=False):
        base = baseline(history, row.sku_id, row.week_no)
        if pd.notna(base) and base > 0:
            ratios.append({
                "category": row.category,
                "festival_label": row.festival_label,
                "ratio": row.weekly_units / base,
            })

    ratios_df = pd.DataFrame(ratios)
    mult_series = ratios_df.groupby(["category", "festival_label"])["ratio"].mean()
    return mult_series.to_dict()


def make_forecast(origin):
    """Compute R5 4-week forecast (origin+1 to origin+4) for all qualifying SKUs."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    sku_master = pd.read_csv("data/sku_master.csv")
    calendar = pd.read_csv("data/calendar.csv")

    # Restrict sales history strictly to weeks <= origin
    history = weekly[weekly["week_no"] <= origin]
    price_map = history.groupby("sku_id")["price_inr"].first().to_dict()
    multipliers = festive_multipliers(origin)

    # Get the 4 forecast weeks (origin + 1 to origin + 4)
    future_weeks = (
        calendar[calendar["week_no"].between(origin + 1, origin + 4)]
        .drop_duplicates(subset=["week_no"])
        .sort_values("week_no")
    )

    rows = []
    for sku in sku_master.itertuples(index=False):
        base = baseline(history, sku.sku_id, origin + 1)
        if pd.isna(base):
            continue  # Cold-start SKU (fewer than 4 non-festive weeks)

        price = price_map[sku.sku_id]
        for wk in future_weeks.itertuples(index=False):
            if wk.is_festive_week == 1:
                mult = multipliers.get((sku.category, wk.festival_label), 1.0)
            else:
                mult = 1.0

            forecast_units = base * mult
            value_inr = forecast_units * price

            rows.append({
                "sku_id": sku.sku_id,
                "week_no": wk.week_no,
                "week_start": wk.week_start,
                "festival_label": wk.festival_label,
                "baseline_units": round(base, 2),
                "multiplier": round(mult, 4),
                "forecast_units": round(forecast_units, 2),
                "price_inr": int(price),
                "value_inr": round(value_inr, 2),
            })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)

    # Part B2: Run forecast at origin 144 and save to outputs/forecast_next4w.csv
    forecast_df = make_forecast(144)
    forecast_df.to_csv("outputs/forecast_next4w.csv", index=False)
    print(f"Saved outputs/forecast_next4w.csv ({len(forecast_df)} rows)\n")

    # Cluster totals per forecast week
    weekly_summary = (
        forecast_df.groupby(["week_no", "week_start", "festival_label"], dropna=False)[
            ["forecast_units", "value_inr"]
        ]
        .sum()
        .reset_index()
    )
    print("=== B2: Cluster Forecast by Week (Origin 144) ===")
    for row in weekly_summary.itertuples(index=False):
        label = row.festival_label if pd.notna(row.festival_label) else "Non-festive"
        print(
            f"Week {row.week_no} ({row.week_start}, {label}): "
            f"{row.forecast_units:,.2f} units | INR {row.value_inr:,.2f}"
        )

    # Identify cold-start SKUs left out
    all_skus = pd.read_csv("data/sku_master.csv")
    cold_start = all_skus[~all_skus["sku_id"].isin(forecast_df["sku_id"])]
    print("\n=== Cold-Start SKUs Left Out (< 4 non-festive weeks) ===")
    for row in cold_start.itertuples(index=False):
        print(f"- {row.sku_id}: {row.sku_name} ({row.category}, launched {row.launch_date})")
