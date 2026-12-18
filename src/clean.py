def clean_df(df):
    """Return a cleaned copy of the raw data. Rows are flagged rather than dropped where possible."""
    # Both sheets cover December 1-9, 2010, so those rows show up twice
    df = df.drop_duplicates()

    df = df.rename(columns={"Customer ID": "CustomerID"})

    # Zero-price rows are stock notes and giveaways, not sales
    df = df[df["Price"] != 0].copy()

    df["Invoice"] = df["Invoice"].astype(str)
    df["Description"] = df["Description"].astype(str).str.strip()
    df["StockCode"] = df["StockCode"].astype(str).str.strip().str.lower()

    # About 1 in 5 rows have no customer. Keep them for sales totals,
    # but leave them out of anything that counts customers.
    df["CustomerID"] = df["CustomerID"].astype("Int64").astype("string").fillna("unknown")

    df["Country"] = df["Country"].replace({"EIRE": "Ireland"})

    # Products are 5 digits plus up to 3 letters. Everything else is postage, fees,
    # adjustments and so on. DCGS codes break the pattern but were checked by hand
    # and are real gift products.
    standard_product = df["StockCode"].str.match(r"^\d{5}[a-z]{0,3}$")
    dcgs_product = df["StockCode"].str.startswith("dcgs")
    df["IsProduct"] = (standard_product | dcgs_product).astype(int)

    # Cancelled invoices start with C and have negative quantities, so adding up
    # Revenue gives sales after cancellations
    df["IsCancelled"] = df["Invoice"].str.startswith("C").astype(int)
    df["Revenue"] = (df["Quantity"] * df["Price"]).round(2)
    df["Month"] = df["InvoiceDate"].dt.strftime("%Y-%m")

    return df.reset_index(drop=True)
