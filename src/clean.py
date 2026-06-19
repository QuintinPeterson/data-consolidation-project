import pandas as pd
from ingest import df

def clean_df(df):
    df.rename(columns={"Customer ID" : "CustomerID"}, inplace=True)

    df["Invoice"] = df["Invoice"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df["Description"] = df["Description"].astype(str)

    df = df[df["Price"] != 0.0]

    df["CustomerID"] = df["CustomerID"].fillna('unknown')
    
    df["CustomerID"] = df["CustomerID"].astype('str')


    return df

df = clean_df(df)
print(df)