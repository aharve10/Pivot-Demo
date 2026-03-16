import streamlit as st
import pandas as pd
import numpy as np

# --- Page Config ---
st.set_page_config(
    page_title="Pivot Table Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    .block-container {
        padding-top: 2rem;
    }

    .dash-hero {
        text-align: center;
        padding: 1.5rem 0 1rem;
    }

    .dash-hero h1 {
        font-family: 'Inter', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }

    .dash-hero p {
        color: #888;
        font-size: 0.95rem;
    }

    .metric-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }

    .metric-card .label {
        font-size: 0.7rem;
        color: #888;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    .metric-card .value {
        font-family: 'Inter', sans-serif;
        font-size: 1.6rem;
        font-weight: 700;
        margin-top: 0.2rem;
    }

    .divider {
        border: none;
        border-top: 1px solid rgba(255,255,255,0.06);
        margin: 1.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def generate_sales_data():
    """Generate a realistic sample sales dataset."""
    np.random.seed(42)
    n = 1500

    regions = ["Northeast", "Southeast", "Midwest", "West", "Southwest"]
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books"]
    subcategories = {
        "Electronics": ["Laptops", "Phones", "Tablets", "Accessories"],
        "Clothing": ["Shirts", "Pants", "Shoes", "Outerwear"],
        "Home & Garden": ["Furniture", "Kitchen", "Lighting", "Tools"],
        "Sports": ["Fitness", "Outdoor", "Team Sports", "Water Sports"],
        "Books": ["Fiction", "Non-Fiction", "Textbooks", "Comics"],
    }
    channels = ["Online", "In-Store", "Wholesale"]
    reps = [
        "Alex Kim", "Jordan Lee", "Taylor Chen", "Morgan Patel",
        "Casey Davis", "Riley Thompson", "Avery Johnson", "Quinn Martinez",
    ]

    dates = pd.date_range("2024-01-01", "2025-12-31", freq="D")

    data = []
    for _ in range(n):
        cat = np.random.choice(categories)
        sub = np.random.choice(subcategories[cat])
        region = np.random.choice(regions)
        channel = np.random.choice(channels)
        rep = np.random.choice(reps)
        date = pd.Timestamp(np.random.choice(dates))

        # Price ranges vary by category
        base_prices = {
            "Electronics": (50, 1200),
            "Clothing": (15, 150),
            "Home & Garden": (20, 500),
            "Sports": (10, 300),
            "Books": (5, 60),
        }
        low, high = base_prices[cat]
        price = round(np.random.uniform(low, high), 2)
        qty = np.random.randint(1, 12)
        discount = np.random.choice([0, 0, 0, 0.05, 0.10, 0.15, 0.20])

        revenue = round(price * qty * (1 - discount), 2)
        cost = round(revenue * np.random.uniform(0.4, 0.75), 2)
        profit = round(revenue - cost, 2)

        data.append({
            "Date": date,
            "Year": date.year,
            "Quarter": f"Q{(date.month - 1) // 3 + 1}",
            "Month": date.strftime("%B"),
            "Region": region,
            "Channel": channel,
            "Sales Rep": rep,
            "Category": cat,
            "Subcategory": sub,
            "Unit Price": price,
            "Quantity": qty,
            "Discount": discount,
            "Revenue": revenue,
            "Cost": cost,
            "Profit": profit,
        })

    return pd.DataFrame(data)


# --- Load Data ---
df = generate_sales_data()

# --- Header ---
st.markdown("""
<div class="dash-hero">
    <h1>📊 Pivot Table Dashboard</h1>
    <p>Explore sales data with dynamic grouping, filtering, and visualization</p>
</div>
""", unsafe_allow_html=True)

# --- Sidebar Filters ---
st.sidebar.header("Filters")

# Date range
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

# Apply date filter
if isinstance(date_range, tuple) and len(date_range) == 2:
    mask = (df["Date"].dt.date >= date_range[0]) & (df["Date"].dt.date <= date_range[1])
    filtered = df[mask].copy()
else:
    filtered = df.copy()

# Category filter
categories = st.sidebar.multiselect(
    "Category",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique()),
)
if categories:
    filtered = filtered[filtered["Category"].isin(categories)]

# Region filter
regions = st.sidebar.multiselect(
    "Region",
    options=sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique()),
)
if regions:
    filtered = filtered[filtered["Region"].isin(regions)]

# Channel filter
channels = st.sidebar.multiselect(
    "Channel",
    options=sorted(df["Channel"].unique()),
    default=sorted(df["Channel"].unique()),
)
if channels:
    filtered = filtered[filtered["Channel"].isin(channels)]

# Search
search = st.sidebar.text_input("Search (Sales Rep or Subcategory)")
if search:
    mask = (
        filtered["Sales Rep"].str.contains(search, case=False, na=False) |
        filtered["Subcategory"].str.contains(search, case=False, na=False)
    )
    filtered = filtered[mask]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**{len(filtered):,}** of **{len(df):,}** records")

# --- KPI Metrics ---
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Total Revenue</div>
        <div class="value">${filtered['Revenue'].sum():,.0f}</div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Total Profit</div>
        <div class="value">${filtered['Profit'].sum():,.0f}</div>
    </div>
    """, unsafe_allow_html=True)
with c3:
    margin = (filtered['Profit'].sum() / filtered['Revenue'].sum() * 100) if filtered['Revenue'].sum() > 0 else 0
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Profit Margin</div>
        <div class="value">{margin:.1f}%</div>
    </div>
    """, unsafe_allow_html=True)
with c4:
    st.markdown(f"""
    <div class="metric-card">
        <div class="label">Units Sold</div>
        <div class="value">{filtered['Quantity'].sum():,}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# --- Pivot Controls ---
st.subheader("Pivot Table")

dimension_cols = ["Year", "Quarter", "Month", "Region", "Channel", "Sales Rep", "Category", "Subcategory"]
value_cols = ["Revenue", "Cost", "Profit", "Quantity", "Unit Price"]
agg_options = ["Sum", "Mean", "Count", "Min", "Max", "Median"]

p1, p2, p3, p4 = st.columns(4)
with p1:
    row_field = st.selectbox("Rows", options=dimension_cols, index=0)
with p2:
    col_options = [d for d in dimension_cols if d != row_field]
    col_field = st.selectbox("Columns", options=[None] + col_options, index=0)
with p3:
    value_field = st.selectbox("Values", options=value_cols, index=0)
with p4:
    agg_func = st.selectbox("Aggregation", options=agg_options, index=0)

# Map display name to pandas function
agg_map = {
    "Sum": "sum",
    "Mean": "mean",
    "Count": "count",
    "Min": "min",
    "Max": "max",
    "Median": "median",
}

# Build pivot table
try:
    if col_field:
        pivot = pd.pivot_table(
            filtered,
            values=value_field,
            index=row_field,
            columns=col_field,
            aggfunc=agg_map[agg_func],
            fill_value=0,
            margins=True,
            margins_name="Total",
        )
    else:
        pivot = pd.pivot_table(
            filtered,
            values=value_field,
            index=row_field,
            aggfunc=agg_map[agg_func],
            fill_value=0,
            margins=True,
            margins_name="Total",
        )

    # Format numbers
    if value_field in ["Revenue", "Cost", "Profit", "Unit Price"] and agg_func != "Count":
        styled = pivot.style.format("${:,.2f}")
    elif agg_func == "Count":
        styled = pivot.style.format("{:,.0f}")
    else:
        styled = pivot.style.format("{:,.2f}")

    st.dataframe(styled, use_container_width=True, height=420)

except Exception as e:
    st.error(f"Could not build pivot table: {str(e)}")
    pivot = None

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# --- Charts ---
st.subheader("Visualization")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    # Bar chart: grouped by row field
    bar_data = filtered.groupby(row_field)[value_field].agg(agg_map[agg_func]).sort_values(ascending=False)

    if len(bar_data) > 0:
        st.markdown(f"**{value_field} by {row_field}** ({agg_func})")
        st.bar_chart(bar_data, height=350)

with chart_col2:
    # If there's a column field, show breakdown
    if col_field:
        chart_pivot = filtered.groupby([row_field, col_field])[value_field].agg(agg_map[agg_func]).unstack(fill_value=0)
        st.markdown(f"**{value_field} by {row_field} and {col_field}** ({agg_func})")
        st.bar_chart(chart_pivot, height=350)
    else:
        # Show a line chart over time if no column field
        if "Date" in filtered.columns:
            monthly = filtered.set_index("Date").resample("M")[value_field].agg(agg_map[agg_func])
            st.markdown(f"**{value_field} Over Time** (Monthly {agg_func})")
            st.line_chart(monthly, height=350)

# --- Footer ---
st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center; color:#555; font-size:0.8rem;'>Built with Streamlit and Pandas // Andrew Harvey</p>",
    unsafe_allow_html=True,
)
