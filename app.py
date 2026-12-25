
import streamlit as st
import pandas as pd
import plotly.express as px

# Page settings
st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

# Load data
delivered = pd.read_csv("delivered_since_launch.csv")
experiment = pd.read_csv("experiment_metrics.csv")

# Title
st.title("🌙 Zippto Night Owl Analytics")
st.markdown(
    "### Are late-night orders making or losing money?"
)
st.caption("Analysis period: 28 September – 22 November 2026")

# Prepare period-level metrics
delivered["hour"] = pd.to_datetime(
    delivered["created_at"]
).dt.hour

delivered["period"] = delivered["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

delivered["rider_cost"] = delivered["hour"].map({
    0: 58, 1: 58, 2: 58, 3: 58,
    4: 42, 5: 42,
    **{h: 34 for h in range(6, 22)},
    22: 42, 23: 42
})

delivered["net_revenue"] = (
    (delivered["gmv"] - delivered["discount"]) * 0.22
    + delivered["delivery_fee"]
)

delivered["contribution_before_store"] = (
    delivered["net_revenue"]
    - delivered["rider_cost"]
    - 7
)

# Night store cost and refund adjustment
refund_adjustment = {
    "Day": -330832.205,
    "Night": -83379.6216
}

period_summary = delivered.groupby("period").agg(
    orders=("order_id", "count"),
    revenue=("net_revenue", "sum"),
    contribution_before_store=("contribution_before_store", "sum")
)

period_summary["refund_adjustment"] = pd.Series(
    refund_adjustment
)

period_summary["store_cost"] = 0.0
period_summary.loc["Night", "store_cost"] = 2060800

period_summary["total_contribution"] = (
    period_summary["contribution_before_store"]
    + period_summary["refund_adjustment"]
    - period_summary["store_cost"]
)

period_summary["contribution_per_order"] = (
    period_summary["total_contribution"]
    / period_summary["orders"]
)

# KPI calculations
day_orders = period_summary.loc["Day", "orders"]
night_orders = period_summary.loc["Night", "orders"]

night_share = night_orders / (day_orders + night_orders) * 100

# KPI cards
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Delivered Orders", f"{day_orders + night_orders:,}")
c2.metric("Night Orders", f"{night_orders:,}")
c3.metric("Night Order Share", f"{night_share:.2f}%")
c4.metric(
    "Night Contribution / Order",
    f"₹{period_summary.loc['Night', 'contribution_per_order']:.2f}"
)

st.divider()

# Day vs Night contribution
st.subheader("1. Day vs Night Contribution")

comparison = period_summary.reset_index()

fig1 = px.bar(
    comparison,
    x="period",
    y="contribution_per_order",
    color="period",
    title="Contribution per Order (₹)",
    text_auto=".2f"
)

st.plotly_chart(fig1, use_container_width=True)

st.dataframe(
    period_summary[
        ["orders", "revenue", "total_contribution",
         "contribution_per_order"]
    ].round(2),
    use_container_width=True
)

# Night customer and order analysis
st.subheader("2. Night Customer Analysis")

col1, col2 = st.columns(2)

with col1:
    st.metric("Night Customers", "8,968")
    st.metric("Repeat Night Customers", "7,687")

with col2:
    st.metric("Night Repeat Rate", "85.72%")
    st.metric("Night Refund Rate", "2.72%")

# City contribution
st.subheader("3. City-wise Night Contribution")

city_data = pd.DataFrame({
    "City": ["Hyderabad", "Gurugram", "Mumbai", "Bengaluru"],
    "Night Orders": [5061, 5239, 8973, 10070],
    "Contribution": [-333672.98, -338924.69, -213377.33, -159750.25],
    "Contribution per Order": [-65.93, -64.69, -23.78, -15.86]
})

fig2 = px.bar(
    city_data,
    x="City",
    y="Contribution per Order",
    color="Contribution per Order",
    title="City-wise Night Contribution per Order (₹)",
    text_auto=".2f"
)

st.plotly_chart(fig2, use_container_width=True)
st.dataframe(city_data, use_container_width=True)

# Experiment analysis
st.subheader("4. Free Delivery Experiment")

experiment_summary = pd.DataFrame({
    "Group": ["Control", "Free Delivery"],
    "Assigned Customers": [20902, 21098],
    "Night Orders": [13589, 15754],
    "Orders per Customer": [0.650, 0.747],
    "Contribution per Customer": [38.44, 25.71],
    "AOV": [474.54, 475.54]
})

st.dataframe(experiment_summary, use_container_width=True)

st.metric("Night Order Frequency Lift", "+14.85%")
st.metric("Contribution Difference per Customer", "−₹12.73")

st.info(
    "Free Delivery increased night-order frequency, "
    "but reduced contribution per assigned customer. "
    "The frequency lift weakened over the experiment period."
)

# Final finding
st.subheader("5. Key Business Finding")

st.error(
    "Night operations are currently loss-making after allocated "
    "night-store costs. Night contribution is ₹24.36 negative "
    "per order, compared with ₹94.88 positive per day order."
)

st.caption("Zippto Night Owl | Data Analytics Project")
