import sqlite3
import pandas as pd
import os

db_path = "data/gold/energy.db"

if not os.path.exists(db_path):
    print(f"❌ Database not found at {db_path}")
else:
    print(f"✅ Database found at {db_path}")
    try:
        conn = sqlite3.connect(db_path)

        print("\n--- Table: state_summary (Top 5) ---")
        df_state = pd.read_sql("SELECT * FROM state_summary LIMIT 5", conn)
        print(df_state.to_string())

        print("\n--- Table: time_summary (Top 5) ---")
        try:
            df_time = pd.read_sql("SELECT * FROM time_summary LIMIT 5", conn)
            print(df_time.to_string())
        except:
            print("⚠️ time_summary table not found.")

        conn.close()
    except Exception as e:
        print(f"❌ Error reading database: {e}")
