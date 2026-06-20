
import pandas as pd
from pathlib import Path

# ingest.py is in src/, so go up twice to reach the project root
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "online_retail_II.xlsx"



def load_raw_data():
    df = pd.read_excel(DATA_PATH)
    return df

df = load_raw_data()
