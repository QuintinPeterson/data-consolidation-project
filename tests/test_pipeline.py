import sqlite3

import pandas as pd
import pytest

from src import analytics
from src.clean import clean_df
from src.database import save_to_db

COLUMNS = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate", "Price", "Customer ID", "Country"]


@pytest.fixture
def raw():
    jan, feb = pd.Timestamp("2010-01-05"), pd.Timestamp("2010-02-05")
    return pd.DataFrame([
        [1, "85123A", "HEART", 10, jan, 2.0, 100.0, "United Kingdom"],
        [1, "85123A", "HEART", 10, jan, 2.0, 100.0, "United Kingdom"],   # exact duplicate
        [1, "POST", "POSTAGE", 1, jan, 5.0, 100.0, "United Kingdom"],    # not a product
        [2, "DCGS0058", "GIFT SET", 1, feb, 8.0, None, "France"],        # no customer
        [3, "22423", "lost", -5, feb, 0.0, None, "United Kingdom"],      # zero price
        ["C4", "85123a ", "HEART", -4, feb, 2.0, 100.0, "United Kingdom"],  # cancellation
    ], columns=COLUMNS)


@pytest.fixture
def con(raw, tmp_path):
    path = tmp_path / "test.db"
    save_to_db(clean_df(raw), path)
    save_to_db(clean_df(raw), path)  # running twice must not double the data
    connection = sqlite3.connect(path)
    yield connection
    connection.close()


def test_clean(raw):
    df = clean_df(raw)
    assert len(df) == 4
    assert df["IsProduct"].tolist() == [1, 0, 1, 1]
    assert df["CustomerID"].tolist() == ["100", "100", "unknown", "100"]
    assert df["StockCode"].iloc[-1] == "85123a"


def test_totals(con):
    result = analytics.totals(con, "2010-01", "2010-02")
    assert result["gross_sales"] == 28
    assert result["cancelled"] == 8
    assert result["net_sales"] == 20
    assert result["orders"] == 2
    assert result["customers"] == 1


def test_filters(con):
    assert analytics.totals(con, "2010-01", "2010-01")["net_sales"] == 20
    assert analytics.totals(con, "2010-01", "2010-02", "France")["net_sales"] == 8
