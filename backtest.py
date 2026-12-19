"""Part C1, C2 & C3: Backtest, MAPE tables, and accuracy bands."""

import os
import pandas as pd


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest():
    """Part C1: Run make_forecast at origins 94, 113, and 134 and save outputs/backtest.csv."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    skus = pd.read_csv("data/sku_master.csv")

    frames = []
    for origin in [94, 113, 134]:
        fc = make_forecast(origin)
        fc["origin"] = origin
        frames.append(fc)

    bt = pd.concat(frames, ignore_index=True)

    # Attach actual weekly_units, is_festive_week, and category
    actuals = weekly[["sku_id", "week_no", "is_festive_week", "weekly_units"]].rename(
        columns={"weekly_units": "actual_units"}
    )
    bt = bt.merge(actuals, on=["sku_id", "week_no"], how="left")
    bt = bt.merge(skus[["sku_id", "category"]], on="sku_id", how="left")

    # No-uplift forecast (baseline alone) and APE for both
    bt["no_uplift_forecast"] = bt["baseline_units"]
    bt["ape_model"] = ape(bt["actual_units"], bt["forecast_units"])
    bt["ape_no_uplift"] = ape(bt["actual_units"], bt["no_uplift_forecast"])

    os.makedirs("outputs", exist_ok=True)
    bt.to_csv("outputs/backtest.csv", index=False)
    print(f"=== C1: Saved outputs/backtest.csv ({len(bt)} rows) ===")
    return bt


def report_mape(bt):
    """Part C2: Print MAPE overall, festive vs non-festive, and by category."""
    print("\n=== C2: Overall MAPE (%) ===")
    overall = pd.DataFrame({
        "model_mape": [bt["ape_model"].mean()],
        "no_uplift_mape": [bt["ape_no_uplift"].mean()],
    }).round(2)
    print(overall.to_string(index=False))

    print("\n=== C2: Festive vs Non-Festive MAPE (%) ===")
    festive = (
        bt.groupby("is_festive_week")[["ape_model", "ape_no_uplift"]]
        .mean()
        .round(2)
        .reset_index()
    )
    festive["week_type"] = festive["is_festive_week"].map({0: "Non-festive", 1: "Festive"})
    print(festive[["week_type", "ape_model", "ape_no_uplift"]].to_string(index=False))

    print("\n=== C2: MAPE by Category (%) ===")
    by_cat = (
        bt.groupby("category")[["ape_model", "ape_no_uplift"]]
        .mean()
        .round(2)
        .reset_index()
        .sort_values("ape_model")
    )
    print(by_cat.to_string(index=False))


def accuracy_band(bt):
    """Part C3: Compute relative error stats, check empirical rule, and add bands to forecast_next4w.csv."""
    e = (bt["actual_units"] - bt["forecast_units"]) / bt["forecast_units"]
    mu = e.mean()
    s = e.std()  # sample standard deviation (ddof=1)

    within_1s = ((e >= mu - s) & (e <= mu + s)).mean() * 100
    within_2s = ((e >= mu - 2 * s) & (e <= mu + 2 * s)).mean() * 100

    # Band coverage on backtest actuals
    bt_lower = bt["forecast_units"] * (1 + mu - 1.96 * s)
    bt_upper = bt["forecast_units"] * (1 + mu + 1.96 * s)
    band_coverage = ((bt["actual_units"] >= bt_lower) & (bt["actual_units"] <= bt_upper)).mean() * 100

    print("\n=== C3: Relative Error & Accuracy Band ===")
    print(f"Mean relative error (mu): {mu:.4f}")
    print(f"Std dev of relative error (s): {s:.4f}")
    print(f"Within mu +/- 1s: {within_1s:.2f}% (empirical rule: 68%)")
    print(f"Within mu +/- 2s: {within_2s:.2f}% (empirical rule: 95%)")
    print(f"Backtest actuals inside 95% band: {band_coverage:.2f}%")

    # Add lower_units and upper_units to outputs/forecast_next4w.csv
    fc = pd.read_csv("outputs/forecast_next4w.csv")
    fc["lower_units"] = (fc["forecast_units"] * (1 + mu - 1.96 * s)).round(2)
    fc["upper_units"] = (fc["forecast_units"] * (1 + mu + 1.96 * s)).round(2)
    fc.to_csv("outputs/forecast_next4w.csv", index=False)
    print("\nUpdated outputs/forecast_next4w.csv with lower_units and upper_units.")



bt_df = run_backtest()
report_mape(bt_df)
accuracy_band(bt_df)
