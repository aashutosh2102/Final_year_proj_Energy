import pandas as pd
import glob
import os


def bronze_to_silver():
    print("🚀 Starting ETL: Bronze -> Silver")

    bronze_path = "data/bronze/*.csv"
    silver_path = "data/silver/energy_clean.parquet"

    files = glob.glob(bronze_path)
    if not files:
        print("❌ No files found in Bronze layer.")
        return

    print(f"📂 Found {len(files)} raw files.")

    df_list = []
    for file in files:
        try:
            state = os.path.basename(file).replace(".csv", "")
            df = pd.read_csv(file)
            df["State"] = state

            # Standardize columns
            df.columns = [c.strip() for c in df.columns]

            # Numeric conversions
            # Based on actual CSV: Solar, Wind, Others...
            df.rename(
                columns={"Others (Biomass, Bagasse, Small Hydel, Etc.)": "Others"},
                inplace=True,
            )

            cols_to_numeric = [
                "Total RE Generated (Energy Saved)",
                "Wind",
                "Solar",
                "Others",
            ]
            for col in cols_to_numeric:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

            df_list.append(df)
        except Exception as e:
            print(f"⚠️ Error processing {file}: {e}")

    if not df_list:
        print("❌ No data processed.")
        return

    df_combined = pd.concat(df_list, ignore_index=True)

    # Save to Silver (Parquet)
    os.makedirs(os.path.dirname(silver_path), exist_ok=True)
    df_combined.to_parquet(silver_path, index=False)
    print(f"✅ Data saved to Silver Layer: {silver_path}")
    print(f"📊 Total Records: {len(df_combined)}")


if __name__ == "__main__":
    bronze_to_silver()
