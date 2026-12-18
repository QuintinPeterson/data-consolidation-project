import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "RetailData.db"


def save_to_db(df, path=DB_PATH):
    """Replace the Retail_Data table, so running the pipeline again never doubles the data."""
    with closing(sqlite3.connect(path)) as con, con:
        df.to_sql("Retail_Data", con, if_exists="replace", index=False)
        con.execute("CREATE INDEX idx_month ON Retail_Data (IsProduct, Month, Country)")
