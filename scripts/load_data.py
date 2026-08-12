import os
import sqlite3
import numpy as np
import pandas as pd


def process_and_classify_inventory(csv_path, db_path):
  print(f"📥 Loading dataset from {csv_path}...")
  if not os.path.exists(csv_path):
    print(f"❌ Error: Could not find dataset at {csv_path}")
    return

  # 1. Load raw data
  df = pd.read_csv(csv_path, encoding="latin-1")
  df.columns = df.columns.str.strip()

  print("⚙️ Calculating actual lead time days from transaction dates...")
  # DataCo dataset typically uses these date columns:
  # 'order date (Date)' and 'shipping date (Date)'
  possible_order_cols = [
      c for c in df.columns if "order date" in c.lower() or "order_date" in c.lower()
  ]
  possible_ship_cols = [
      c for c in df.columns if "shipping date" in c.lower() or "ship_date" in c.lower()
  ]

  if possible_order_cols and possible_ship_cols:
    order_col = possible_order_cols[0]
    ship_col = possible_ship_cols[0]
    print(f"   Using columns: '{order_col}' and '{ship_col}'")

    # Convert to datetime and calculate difference
    df["order_dt"] = pd.to_datetime(df[order_col], errors="coerce")
    df["ship_dt"] = pd.to_datetime(df[ship_col], errors="coerce")
    df["actual_lead_time_days"] = (df["ship_dt"] - df["order_dt"]).dt.days
  else:
    print(
        "⚠️ Warning: Could not find exact date columns. Defaulting lead time"
        " to 0."
    )
    df["actual_lead_time_days"] = 0

  print("⚙️ Processing ABC Classification (Pareto 80/15/5 Revenue Share)...")
  product_sales = (
      df.groupby("Product Name")["Sales"].sum().reset_index(name="Total_Sales")
  )
  product_sales = product_sales.sort_values(
      by="Total_Sales", ascending=False
  ).reset_index(drop=True)

  product_sales["Cumulative_Revenue"] = product_sales["Total_Sales"].cumsum()
  total_rev = product_sales["Total_Sales"].sum()
  product_sales["Cumulative_Pct"] = (
      product_sales["Cumulative_Revenue"] / total_rev
      if total_rev > 0
      else 0
  )

  def assign_abc(pct):
    if pct <= 0.80:
      return "A"
    elif pct <= 0.95:
      return "B"
    else:
      return "C"

  product_sales["ABC_Class"] = product_sales["Cumulative_Pct"].apply(assign_abc)

  print("⚙️ Processing XYZ Classification (Demand Variability via CV over time)...")

  if "order_dt" in df.columns and df["order_dt"].notna().any():
    # Aggregate demand into weekly buckets per product so CV reflects real
    # period-over-period volatility, not per-line-item order size.
    df["order_period"] = df["order_dt"].dt.to_period("W").astype(str)

    demand_by_period = (
        df.groupby(["Product Name", "order_period"])["Order Item Quantity"]
        .sum()
        .reset_index(name="Period_Quantity")
    )

    # Pivot so every product gets an entry for every observed period,
    # filling non-selling weeks with 0 — this is what makes intermittent /
    # unpredictable sellers show up with a high CV instead of being masked.
    demand_pivot = demand_by_period.pivot_table(
        index="Product Name",
        columns="order_period",
        values="Period_Quantity",
        fill_value=0,
    )

    product_demand = demand_pivot.agg(["mean", "std"], axis=1).reset_index()
    product_demand["std"] = product_demand["std"].fillna(0)
    product_demand["mean"] = product_demand["mean"].replace(0, np.nan)
    product_demand["CV"] = product_demand["std"] / product_demand["mean"]
    product_demand["CV"] = product_demand["CV"].fillna(0)
  else:
    print(
        "⚠️ Warning: No valid order date column found — falling back to"
        " per-line-item quantity CV (less representative of true demand"
        " volatility)."
    )
    product_demand = (
        df.groupby("Product Name")["Order Item Quantity"]
        .agg(["mean", "std"])
        .reset_index()
    )
    product_demand["std"] = product_demand["std"].fillna(0)
    product_demand["mean"] = product_demand["mean"].replace(0, 1)
    product_demand["CV"] = product_demand["std"] / product_demand["mean"]

  def assign_xyz(cv):
    if cv < 0.5:
      return "X"
    elif cv <= 1.0:
      return "Y"
    else:
      return "Z"

  product_demand["XYZ_Class"] = product_demand["CV"].apply(assign_xyz)

  classifications = pd.merge(
      product_sales[["Product Name", "ABC_Class"]],
      product_demand[["Product Name", "XYZ_Class", "CV"]],
      on="Product Name",
  )
  classifications["ABC_XYZ"] = (
      classifications["ABC_Class"] + classifications["XYZ_Class"]
  )

  df_enriched = pd.merge(
      df,
      classifications[
          ["Product Name", "ABC_Class", "XYZ_Class", "ABC_XYZ", "CV"]
      ],
      on="Product Name",
      how="left",
  )

  os.makedirs(os.path.dirname(db_path), exist_ok=True)

  print(f"💾 Saving enriched records into SQLite database at {db_path}...")
  conn = sqlite3.connect(db_path)
  df_enriched.to_sql(
      "supply_chain_transactions", conn, if_exists="replace", index=False
  )
  conn.close()
  print("✅ Successfully updated SQLite database with lead times and ABC-XYZ!")


if __name__ == "__main__":
  CSV_FILE = "data/DataCoSupplyChainDataset.csv"
  DB_FILE = "database/inventory_engine.db"
  process_and_classify_inventory(CSV_FILE, DB_FILE)