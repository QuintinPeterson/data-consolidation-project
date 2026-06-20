import pandas as pd
import re
from ingest import df

def clean_df(df):
    df.rename(columns={"Customer ID" : "CustomerID"}, inplace=True)

    df["Invoice"] = df["Invoice"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df["Description"] = df["Description"].astype(str)

    df = df[df["Price"] != 0.0]

    df["CustomerID"] = df["CustomerID"].fillna('unknown')
    
    df["CustomerID"] = df["CustomerID"].astype('str')

    df["StockCode"] = df['StockCode'].str.strip()
    df["StockCode"] = df['StockCode'].str.lower()

    standard_product = df["StockCode"].str.match(r'^\d{5}[A-Za-z]{0,3}$')
    dcgs_product = df["StockCode"].str.startswith('dcgs')   # "DCGS prefix manually confirmed as a real product family (digital/gift sets), kept despite format."
    is_product = standard_product | dcgs_product
    #df[is_product] set for product revenue analysis


    return df

df = clean_df(df)
