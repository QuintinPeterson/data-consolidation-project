"""
download_data.py — fetches the UCI Online Retail II dataset.

Run once on each machine after cloning:
    python download_data.py

Raw data is intentionally NOT tracked in Git (see .gitignore),
so this script is how the pipeline stays reproducible across machines.
"""

from pathlib import Path
import ssl
import urllib.request
import zipfile
import certifi

# Resolve paths relative to this file — same pattern as your clean.py fix,
# so it works no matter which directory you run it from.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
XLSX_PATH = DATA_DIR / "online_retail_II.xlsx"
ZIP_PATH = DATA_DIR / "online_retail_II.zip"

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"


def main():
    if XLSX_PATH.exists():
        print(f"Dataset already present at {XLSX_PATH} — nothing to do.")
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # certifi provides a valid CA bundle, which fixes the macOS
    # Python 3.11 SSL certificate error you ran into earlier.
    ctx = ssl.create_default_context(cafile=certifi.where())

    print(f"Downloading from {URL} ...")
    with urllib.request.urlopen(URL, context=ctx) as resp, open(ZIP_PATH, "wb") as out:
        out.write(resp.read())

    print("Extracting ...")
    with zipfile.ZipFile(ZIP_PATH) as z:
        z.extractall(DATA_DIR)

    ZIP_PATH.unlink()  # remove the zip, keep only the xlsx

    if XLSX_PATH.exists():
        print(f"Done. Dataset ready at {XLSX_PATH}")
    else:
        print(f"Extracted, but expected filename not found. "
              f"Check {DATA_DIR} for the actual file name and adjust XLSX_PATH.")


if __name__ == "__main__":
    main()