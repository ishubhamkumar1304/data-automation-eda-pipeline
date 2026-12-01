"""Clean retail transaction CSVs and produce reproducible reporting outputs."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLUMNS = ["order_id", "date", "region", "product", "quantity", "unit_price"]


def run(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(source, dtype={"order_id": "string"})
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    frame = raw[COLUMNS].copy()
    frame["order_id"] = frame["order_id"].str.strip().replace("", pd.NA)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    for column in ["region", "product"]:
        frame[column] = frame[column].astype("string").str.strip().str.title().replace("", pd.NA)
    for column in ["quantity", "unit_price"]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    valid = frame.notna().all(axis=1) & frame["quantity"].gt(0) & frame["quantity"].mod(1).eq(0) & frame["unit_price"].gt(0)
    clean = frame.loc[valid].copy()
    duplicates = clean.duplicated("order_id", keep="first")
    rejected = raw.loc[~valid | raw.index.isin(clean.index[duplicates])].copy()
    rejected["reason"] = ["duplicate order ID" if i in clean.index[duplicates] else "missing or invalid field" for i in rejected.index]
    clean = clean.loc[~duplicates].copy()
    if clean.empty:
        raise ValueError("No valid transactions")
    clean["quantity"] = clean["quantity"].astype(int)
    clean["revenue"] = (clean["quantity"] * clean["unit_price"]).round(2)
    clean["month"] = clean["date"].dt.to_period("M").astype(str)
    region = clean.groupby("region", as_index=False).agg(orders=("order_id", "count"), revenue=("revenue", "sum"))
    monthly = clean.groupby("month", as_index=False).agg(orders=("order_id", "count"), revenue=("revenue", "sum"))
    clean.to_csv(destination / "clean_transactions.csv", index=False)
    rejected.to_csv(destination / "rejected_rows.csv", index=False)
    region.to_csv(destination / "region_kpis.csv", index=False)
    monthly.to_csv(destination / "monthly_kpis.csv", index=False)
    summary = {"input_rows": len(raw), "accepted_rows": len(clean), "rejected_rows": len(rejected), "duplicate_rows": int(duplicates.sum()), "total_revenue": round(float(clean.revenue.sum()), 2)}
    (destination / "summary.json").write_text(json.dumps(summary, indent=2))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].bar(region.region, region.revenue, color="#246b8e")
    axes[0].set(title="Revenue by region", ylabel="Revenue (INR)")
    axes[1].plot(monthly.month, monthly.revenue, marker="o", color="#167d78")
    axes[1].set(title="Monthly revenue", ylabel="Revenue (INR)")
    axes[1].tick_params(axis="x", rotation=30)
    fig.suptitle("Retail data quality and sales analysis | Synthetic data")
    fig.tight_layout()
    fig.savefig(destination / "dashboard.png", dpi=140)
    plt.close(fig)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/transactions.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    print(json.dumps(run(args.input, args.output), indent=2))
