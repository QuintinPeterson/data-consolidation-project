from src.clean import clean_df
from src.database import DB_PATH, save_to_db
from src.ingest import load_raw_data


def main():
    print("Reading the Excel file (takes a minute or two)...")
    raw = load_raw_data()
    print(f"  {len(raw):,} rows")

    clean = clean_df(raw)
    print(f"Cleaned: {len(clean):,} rows left")

    save_to_db(clean)
    print(f"Saved to {DB_PATH.name}")


if __name__ == "__main__":
    main()
