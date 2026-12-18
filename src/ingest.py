from pathlib import Path

import pandas as pd

# ingest.py is in src/, so go up twice to reach the project root
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "online_retail_II.xlsx"


def load_raw_data(path=DATA_PATH):
    """Read both yearly sheets and stack them into one table."""
    sheets = pd.read_excel(path, sheet_name=None)
    return pd.concat(sheets.values(), ignore_index=True)
