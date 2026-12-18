import sqlite3
from contextlib import closing

import altair as alt
import pandas as pd
import streamlit as st

from src import analytics
from src.database import DB_PATH

BLUE = "#257de0"

st.set_page_config(page_title="Online retail sales", layout="wide")

if not DB_PATH.exists():
    st.error("No database yet. Run `python src/download_data.py`, then `python run_pipeline.py`.")
    st.stop()


@st.cache_data(show_spinner="Running the query...")
def query(name, *filters):
    with closing(sqlite3.connect(DB_PATH)) as con:
        return getattr(analytics, name)(con, *filters)


def month_label(month):
    return pd.Timestamp(month).strftime("%b %Y")


def bar_chart(data, label, tooltip):
    """Horizontal bars, biggest first, with the sales figure at the end of each bar."""
    base = alt.Chart(data).encode(
        y=alt.Y(f"{label}:N", sort=None, title=None, axis=alt.Axis(labelLimit=240, ticks=False, domain=False)),
        x=alt.X("net_sales:Q", title=None, axis=None, scale=alt.Scale(domainMax=data["net_sales"].max() * 1.35)),
        tooltip=tooltip,
    )
    bars = base.mark_bar(color=BLUE, cornerRadiusEnd=4, height=18)
    values = base.mark_text(align="left", dx=5, color="#666666").encode(text=alt.Text("net_sales:Q", format=",.0f"))
    return (bars + values).properties(height=32 * len(data))


st.title("Online retail sales")
st.write(
    "Two years of orders from a UK online gift shop, December 2009 to December 2011. "
    "Sales are in pounds, after cancellations, and leave out postage and fees."
)

months, countries = query("get_filters")
left, right = st.columns([2, 1])
start, end = left.select_slider("Months", options=months, value=(months[0], months[-1]), format_func=month_label)
country = right.selectbox("Country", ["All"] + countries)
filters = (start, end, country)

totals = query("totals", *filters)
if totals["orders"] == 0:
    st.info("No sales match these filters. Try a wider range of months.")
    st.stop()

a, b, c, d = st.columns(4)
a.metric("Net sales", f"£{totals['net_sales']:,.0f}")
b.metric("Orders", f"{totals['orders']:,.0f}")
c.metric("Average order", f"£{totals['gross_sales'] / totals['orders']:,.0f}", help="Before cancellations")
d.metric("Cancelled", f"{totals['cancelled'] / totals['gross_sales']:.1%}", help="Cancellations as a share of sales")

st.subheader("Net sales by month")
monthly = query("monthly_sales", *filters)
monthly["date"] = pd.to_datetime(monthly["Month"])
hover = alt.selection_point(on="pointerover", nearest=True, fields=["date"], empty=False)
base = alt.Chart(monthly).encode(
    x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %Y", labelAngle=0, grid=False)),
    y=alt.Y("net_sales:Q", title="Net sales (£)", axis=alt.Axis(format="~s", tickCount=5)),
)
points = base.mark_point(color=BLUE, filled=True, size=70).encode(
    opacity=alt.condition(hover, alt.value(1), alt.value(0)),
    tooltip=[
        alt.Tooltip("date:T", title="Month", format="%B %Y"),
        alt.Tooltip("net_sales:Q", title="Net sales (£)", format=",.0f"),
        alt.Tooltip("orders:Q", title="Orders", format=","),
    ],
).add_params(hover)
st.altair_chart((base.mark_line(color=BLUE, strokeWidth=2) + points).properties(height=300), width="stretch")
if end == months[-1]:
    st.caption("December 2011 only runs through the 9th, so it looks lower than it really is.")

left, right = st.columns(2, gap="large")
with left:
    st.subheader("Top products")
    st.caption("Net sales (£)")
    st.altair_chart(bar_chart(query("top_products", *filters), "product", [
        alt.Tooltip("product:N", title="Product"),
        alt.Tooltip("net_sales:Q", title="Net sales (£)", format=",.0f"),
        alt.Tooltip("units:Q", title="Units", format=","),
    ]), width="stretch")

with right:
    st.subheader("Top countries outside the UK")
    st.caption("Net sales (£)")
    if country == "All":
        st.altair_chart(bar_chart(query("top_countries", *filters), "country", [
            alt.Tooltip("country:N", title="Country"),
            alt.Tooltip("net_sales:Q", title="Net sales (£)", format=",.0f"),
            alt.Tooltip("orders:Q", title="Orders", format=","),
        ]), width="stretch")
    else:
        st.info("Set Country to All to compare countries.")

st.subheader("Who the sales come from")
groups = query("customer_groups", *filters)
if len(groups) < 10:
    st.info("Not enough customers match these filters to compare groups.")
else:
    customers, repeat = groups["customers"].sum(), groups["repeat_customers"].sum()
    st.write(
        f"The top 10% of customers bring in **{groups['share'].iloc[0]:.0%}** of sales, and "
        f"**{repeat / customers:.0%}** of the {customers:,} customers ordered more than once."
    )
    labels = ["Top 10%"] + [f"{i * 10}-{i * 10 + 10}%" for i in range(1, 9)] + ["Bottom 10%"]
    groups["group"] = labels
    base = alt.Chart(groups).encode(
        x=alt.X("group:N", sort=None, title="Customers, ranked by how much they spent", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("share:Q", title="Share of sales", axis=alt.Axis(format="%", tickCount=4)),
        tooltip=[
            alt.Tooltip("group:N", title="Group"),
            alt.Tooltip("customers:Q", title="Customers", format=","),
            alt.Tooltip("net_sales:Q", title="Net sales (£)", format=",.0f"),
            alt.Tooltip("share:Q", title="Share of sales", format=".1%"),
        ],
    )
    st.altair_chart(base.mark_bar(color=BLUE, cornerRadiusEnd=4, size=24).properties(height=260), width="stretch")
    st.caption("Only counts orders with a customer ID.")
