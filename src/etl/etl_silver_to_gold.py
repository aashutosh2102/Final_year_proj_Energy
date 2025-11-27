import pandas as pd
import os
import sqlite3


def silver_to_gold():
    print("🚀 Starting ETL: Silver -> Gold")

    silver_path = "data/silver/energy_clean.parquet"
    gold_path_agg = "data/gold/energy_agg.parquet"
    db_path = "data/gold/energy.db"

    if not os.path.exists(silver_path):
        print("❌ Silver data not found.")
        return

    df = pd.read_parquet(silver_path)
    print(f"📂 Loaded {len(df)} records from Silver Layer.")

    # Aggregation 1: Total RE by State
    # Columns: Solar, Wind, Others
    cols_to_agg = ["Total RE Generated (Energy Saved)", "Wind", "Solar", "Others"]
    # Ensure columns exist
    cols_to_agg = [c for c in cols_to_agg if c in df.columns]

    df_state = df.groupby("State")[cols_to_agg].sum().reset_index()
    df_state = df_state.sort_values(
        "Total RE Generated (Energy Saved)", ascending=False
    )

    # Aggregation 2: Time Series (if Date exists)
    df_time = pd.DataFrame()
    if "Date" in df.columns:
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        df_time = (
            df.groupby("Month")[["Total RE Generated (Energy Saved)"]]
            .sum()
            .reset_index()
        )

    # Save to Gold (Parquet)
    os.makedirs(os.path.dirname(gold_path_agg), exist_ok=True)
    df_state.to_parquet(gold_path_agg, index=False)
    print(f"✅ Aggregated data saved to Gold Layer: {gold_path_agg}")

    # Save to SQLite for Dashboard
    conn = sqlite3.connect(db_path)
    df_state.to_sql("state_summary", conn, if_exists="replace", index=False)
    if not df_time.empty:
        df_time.to_sql("time_summary", conn, if_exists="replace", index=False)
    conn.close()
    print(f"✅ Data saved to SQLite: {db_path}")


if __name__ == "__main__":
    silver_to_gold()
