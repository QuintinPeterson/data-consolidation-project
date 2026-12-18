# Online retail data consolidation

Takes two years of messy order data from Excel, cleans it, loads it into SQLite, and shows it in a dashboard built on SQL queries.

![Dashboard](docs/dashboard.png)

## What the data shows

- **A few customers matter a lot.** The top 10% bring in 63% of the sales that can be tied to a customer, and 72% of customers ordered more than once.
- **Sales peak every fall.** They climb from September and top out in November at about £1.4 million, roughly twice a normal month.
- **Growth came from bigger orders.** Net sales rose 2% in the second year (December to November) even though the number of orders fell 4%.

## How it works

```
Excel (2 sheets)  ->  ingest.py  ->  clean.py  ->  database.py (SQLite)  ->  analytics.py (SQL)  ->  app.py
```

1.07 million raw rows become 1.03 million clean ones.

## Cleaning decisions

| Problem | What I did |
|---|---|
| Both sheets cover December 1-9, 2010 | Dropped exact duplicates, so those sales aren't counted twice |
| Zero-price rows (stock notes, giveaways) | Removed, since they aren't sales |
| Postage, fees and adjustments mixed in with products | Flagged by stock code pattern and left out of product sales |
| `DCGS` codes don't match the pattern | Checked by hand and kept, because they're real gift products |
| Cancelled orders | Kept as negative rows, so totals come out after cancellations |
| 22% of rows have no customer ID | Marked `unknown`: counted in sales, left out of customer stats |

Dropping exact duplicates also removes repeated lines within a single invoice. Some of those could be real, but they only change net sales by 0.3%.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/download_data.py    # gets the dataset (about 45 MB)
python run_pipeline.py         # builds RetailData.db, takes a minute or two
streamlit run app.py           # opens the dashboard
python -m pytest               # runs the tests
```

Running the pipeline again replaces the table, so it never doubles the data.

## Data

[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) from the UCI Machine Learning Repository. `src/notebook.ipynb` has my first look at the data, using only the first sheet.
