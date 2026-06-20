from clean import df
import pandas as pd
import sqlite3

from pathlib import Path
DB_PATH = Path(__file__).resolve().parent.parent / "RetailData.db"

with sqlite3.connect('RetailData.db') as con:
    df.to_sql("Retail_Data", con, if_exists="replace", index=False)

print(f"Loaded {len(df):,} rows into {DB_PATH.name}")
