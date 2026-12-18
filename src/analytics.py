import pandas as pd

# Every query looks at products only and takes the same filters
FILTERS = """
    IsProduct = 1
    AND Month BETWEEN :start AND :end
    AND (:country = 'All' OR Country = :country)
"""


def run(con, sql, start, end, country="All"):
    return pd.read_sql_query(sql, con, params={"start": start, "end": end, "country": country})


def get_filters(con):
    """Months and countries to choose from."""
    months = pd.read_sql_query(
        "SELECT DISTINCT Month FROM Retail_Data WHERE IsProduct = 1 ORDER BY Month", con)["Month"]
    countries = pd.read_sql_query(
        "SELECT Country FROM Retail_Data WHERE IsProduct = 1 GROUP BY Country ORDER BY SUM(Revenue) DESC", con)["Country"]
    return months.tolist(), countries.tolist()


def totals(con, *filters):
    return run(con, f"""
        SELECT
            COALESCE(SUM(Revenue), 0) AS net_sales,
            COALESCE(SUM(CASE WHEN IsCancelled = 0 THEN Revenue END), 0) AS gross_sales,
            COALESCE(-SUM(CASE WHEN IsCancelled = 1 THEN Revenue END), 0) AS cancelled,
            COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END) AS orders,
            COUNT(DISTINCT CASE WHEN IsCancelled = 0 AND CustomerID <> 'unknown' THEN CustomerID END) AS customers
        FROM Retail_Data
        WHERE {FILTERS}
    """, *filters).iloc[0]


def monthly_sales(con, *filters):
    return run(con, f"""
        SELECT Month,
               SUM(Revenue) AS net_sales,
               COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END) AS orders
        FROM Retail_Data
        WHERE {FILTERS}
        GROUP BY Month
        ORDER BY Month
    """, *filters)


def top_products(con, *filters):
    """Top 10 products. Descriptions vary for the same code, so use the most common one."""
    return run(con, f"""
        WITH sales AS (
            SELECT StockCode, SUM(Revenue) AS net_sales, SUM(Quantity) AS units
            FROM Retail_Data
            WHERE {FILTERS}
            GROUP BY StockCode
            ORDER BY net_sales DESC
            LIMIT 10
        ),
        names AS (
            SELECT StockCode, Description,
                   ROW_NUMBER() OVER (PARTITION BY StockCode ORDER BY COUNT(*) DESC, Description) AS pick
            FROM Retail_Data
            WHERE StockCode IN (SELECT StockCode FROM sales)
            GROUP BY StockCode, Description
        )
        SELECT names.Description AS product, sales.net_sales, sales.units
        FROM sales
        JOIN names ON names.StockCode = sales.StockCode AND names.pick = 1
        ORDER BY sales.net_sales DESC
    """, *filters)


def top_countries(con, *filters):
    """Top 10 countries outside the UK, which is most of the business."""
    return run(con, f"""
        SELECT Country AS country, SUM(Revenue) AS net_sales,
               COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END) AS orders
        FROM Retail_Data
        WHERE {FILTERS} AND Country <> 'United Kingdom'
        GROUP BY Country
        ORDER BY net_sales DESC
        LIMIT 10
    """, *filters)


def customer_groups(con, *filters):
    """Split known customers into ten equal groups by how much they spent."""
    return run(con, f"""
        WITH spend AS (
            SELECT CustomerID,
                   SUM(Revenue) AS net_sales,
                   COUNT(DISTINCT CASE WHEN IsCancelled = 0 THEN Invoice END) AS orders
            FROM Retail_Data
            WHERE {FILTERS} AND CustomerID <> 'unknown'
            GROUP BY CustomerID
            HAVING orders > 0
        ),
        ranked AS (
            SELECT *, NTILE(10) OVER (ORDER BY net_sales DESC) AS spend_group
            FROM spend
        )
        SELECT spend_group,
               COUNT(*) AS customers,
               SUM(net_sales) AS net_sales,
               SUM(net_sales) / SUM(SUM(net_sales)) OVER () AS share,
               SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) AS repeat_customers
        FROM ranked
        GROUP BY spend_group
        ORDER BY spend_group
    """, *filters)
