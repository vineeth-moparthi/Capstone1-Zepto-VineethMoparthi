"""Clean raw daily sales data (Part A1)."""

import numpy as np
import pandas as pd


def clean_data():
    """Apply the five A1 cleaning rules in order and save clean_daily_sales.csv."""
    df = pd.read_csv("data/raw_daily_sales.csv")

    # Rule 1: Drop exact duplicate rows
    print("Before Rule 1:", len(df), "rows,", df["sku_id"].nunique(), "SKUs")
    df = df.drop_duplicates()
    print("After Rule 1: ", len(df), "rows,", df["sku_id"].nunique(), "SKUs\n")

    # Rule 2: Strip spaces from sku_id and make it uppercase
    print("Before Rule 2:", len(df), "rows,", df["sku_id"].nunique(), "SKUs")
    df["sku_id"] = df["sku_id"].str.strip().str.upper()
    print("After Rule 2: ", len(df), "rows,", df["sku_id"].nunique(), "SKUs\n")

    # Rule 3: Turn selling_price text into whole number price_inr
    print("Before Rule 3:", len(df), "rows,", df["sku_id"].nunique(), "SKUs")
    df["price_inr"] = df["selling_price"].astype(str).str.replace(r"[^0-9]", "", regex=True).astype(int)
    print("After Rule 3: ", len(df), "rows,", df["sku_id"].nunique(), "SKUs\n")

    # Rule 4: Set units_sold above 1,000 to blank (NaN)
    print("Before Rule 4:", len(df), "rows,", df["sku_id"].nunique(), "SKUs")
    rule4_count = (df["units_sold"] > 1000).sum()
    df.loc[df["units_sold"] > 1000, "units_sold"] = np.nan
    print("After Rule 4: ", len(df), "rows,", df["sku_id"].nunique(), "SKUs | Blanked:", rule4_count, "\n")

    # Rule 5: Keep all other blank units_sold as blank
    print("Before Rule 5:", len(df), "rows,", df["sku_id"].nunique(), "SKUs")
    total_blanks = df["units_sold"].isna().sum()
    print("After Rule 5: ", len(df), "rows,", df["sku_id"].nunique(), "SKUs | Total blanks:", total_blanks, "\n")

    # Save cleaned file
    df = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
    df.to_csv("data/clean_daily_sales.csv", index=False)
    print("Saved data/clean_daily_sales.csv")


if __name__ == "__main__":
    clean_data()
