
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Global Fleet Analytics",
    page_icon="✈️",
    layout="wide"
)

# --------------------------------
# CUSTOM CSS
# --------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0B1220;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

h1, h2, h3 {
    color: #FFFFFF;
}

div[data-testid="stMetric"] {
    background: #17263D;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263B58;
}

div[data-testid="stMetricLabel"] {
    color: #AFC3D9;
}

div[data-testid="stMetricValue"] {
    color: #50B8FF;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# LOAD DATA
# --------------------------------

@st.cache_data
def load_data():

    df = pd.read_csv("../DataSets/Global_Fleet.csv")

    df = df.drop(
        columns=["Unnamed: 0"],
        errors="ignore"
    )

    df = df.rename(columns={
        "TotalCost(Current)": "TotalCost_Current"
    })

    # Clean cost column
    df["TotalCost_Current"] = pd.to_numeric(
        df["TotalCost_Current"]
        .astype(str)
        .str.replace(r"[$,\s]", "", regex=True),
        errors="coerce"
    )

    # Convert numeric columns
    numeric_cols = [
        "Current", "Historic", "Total",
        "TotalCost_Current", "AverageAge"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df[numeric_cols] = df[numeric_cols].fillna(0)

    # Clean categorical columns
    for col in ["AircraftType", "ParentAirline", "Region"]:
        df[col] = df[col].fillna("Unknown")

    return df


try:
    df = load_data()
except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()


# --------------------------------
# HEADER
# --------------------------------

st.title("✈️ GLOBAL FLEET ANALYTICS")
st.caption(
    "Global Aircraft Fleet | Airline Intelligence | "
    "Regional Distribution | Cost Analysis"
)

st.divider()


# --------------------------------
# SIDEBAR FILTERS
# --------------------------------

st.sidebar.title("⚙️ Dashboard Filters")

regions = sorted(df["Region"].unique())

selected_regions = st.sidebar.multiselect(
    "Select Region",
    regions,
    default=regions
)

filtered = df[df["Region"].isin(selected_regions)]

airlines = sorted(filtered["ParentAirline"].unique())

selected_airlines = st.sidebar.multiselect(
    "Select Airlines",
    airlines,
    default=airlines
)

filtered = filtered[
    filtered["ParentAirline"].isin(selected_airlines)
]

aircrafts = sorted(filtered["AircraftType"].unique())

selected_aircrafts = st.sidebar.multiselect(
    "Select Aircraft Type",
    aircrafts,
    default=aircrafts
)

filtered = filtered[
    filtered["AircraftType"].isin(selected_aircrafts)
]

st.sidebar.divider()

st.sidebar.caption("Global Fleet Analytics Dashboard")


# --------------------------------
# KPI SECTION
# --------------------------------

st.subheader("📊 Fleet Overview")

total_current = filtered["Current"].sum()
total_historic = filtered["Historic"].sum()
total_aircraft = filtered["Total"].sum()
total_cost = filtered["TotalCost_Current"].sum()

avg_age = filtered["AverageAge"].mean()

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Current Aircraft",
    f"{total_current:,.0f}"
)

c2.metric(
    "Historic Aircraft",
    f"{total_historic:,.0f}"
)

c3.metric(
    "Total Aircraft",
    f"{total_aircraft:,.0f}"
)

c4.metric(
    "Average Fleet Age",
    f"{avg_age:.2f} Years"
)

c5, c6 = st.columns(2)

c5.metric(
    "Total Fleet Cost",
    f"${total_cost:,.0f}"
)

c6.metric(
    "Airlines",
    filtered["ParentAirline"].nunique()
)

st.divider()


# --------------------------------
# AIRLINE ANALYSIS
# --------------------------------

st.subheader("🏢 Airline Fleet Analysis")

a = (
    filtered.groupby("ParentAirline")["Current"]
    .sum()
    .nlargest(10)
    .reset_index()
)

fig1 = px.bar(
    a,
    x="ParentAirline",
    y="Current",
    color="Current",
    title="Top 10 Airlines by Current Fleet",
    text_auto=True,
    template="plotly_dark",
    color_continuous_scale="Blues"
)

fig1.update_layout(
    xaxis_tickangle=-45,
    plot_bgcolor="#111C30",
    paper_bgcolor="#111C30"
)

st.plotly_chart(fig1, use_container_width=True)


# --------------------------------
# AIRCRAFT ANALYSIS
# --------------------------------

st.subheader("🛩️ Aircraft Type Analysis")

b = (
    filtered.groupby("AircraftType")["Current"]
    .sum()
    .nlargest(10)
    .reset_index()
)

fig2 = px.bar(
    b,
    x="AircraftType",
    y="Current",
    color="Current",
    title="Top 10 Aircraft Types",
    text_auto=True,
    template="plotly_dark",
    color_continuous_scale="Teal"
)

fig2.update_layout(
    xaxis_tickangle=-45,
    plot_bgcolor="#111C30",
    paper_bgcolor="#111C30"
)

st.plotly_chart(fig2, use_container_width=True)


# --------------------------------
# REGIONAL ANALYSIS
# --------------------------------

st.subheader("🌍 Regional Fleet Distribution")

c = (
    filtered.groupby("Region")["Current"]
    .sum()
    .reset_index()
)

fig3 = px.pie(
    c,
    names="Region",
    values="Current",
    hole=0.45,
    title="Current Fleet Distribution by Region",
    template="plotly_dark"
)

st.plotly_chart(fig3, use_container_width=True)


# --------------------------------
# FLEET AGE ANALYSIS
# --------------------------------

st.subheader("📅 Airline Fleet Age Analysis")

d = (
    filtered.groupby("ParentAirline")["AverageAge"]
    .mean()
    .nlargest(10)
    .reset_index()
)

e = (
    filtered.groupby("ParentAirline")["AverageAge"]
    .mean()
    .nsmallest(10)
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    fig4 = px.bar(
        d,
        x="ParentAirline",
        y="AverageAge",
        title="10 Airlines with Oldest Average Fleet",
        color="AverageAge",
        template="plotly_dark"
    )

    fig4.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig4, use_container_width=True)


with col2:

    fig5 = px.bar(
        e,
        x="ParentAirline",
        y="AverageAge",
        title="10 Airlines with Youngest Average Fleet",
        color="AverageAge",
        template="plotly_dark"
    )

    fig5.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig5, use_container_width=True)


# --------------------------------
# COST ANALYSIS
# --------------------------------

st.subheader("💰 Fleet Cost Analysis")

f = (
    filtered.groupby("ParentAirline")["TotalCost_Current"]
    .sum()
    .nlargest(10)
    .reset_index()
)

fig6 = px.bar(
    f,
    x="ParentAirline",
    y="TotalCost_Current",
    title="Top 10 Airlines by Current Fleet Cost",
    color="TotalCost_Current",
    template="plotly_dark"
)

fig6.update_layout(xaxis_tickangle=-45)

st.plotly_chart(fig6, use_container_width=True)


# --------------------------------
# CUSTOM EXPLORER
# --------------------------------

st.divider()

st.subheader("🔍 Custom Fleet Explorer")

tab1, tab2, tab3 = st.tabs([
    "Airline Explorer",
    "Aircraft Explorer",
    "Regional Explorer"
])

with tab1:

    airline = st.selectbox(
        "Choose Airline",
        sorted(filtered["ParentAirline"].unique())
    )

    airline_data = filtered[
        filtered["ParentAirline"] == airline
    ]

    st.dataframe(
        airline_data,
        use_container_width=True
    )

    fig7 = px.bar(
        airline_data,
        x="AircraftType",
        y="Current",
        color="AircraftType",
        title=f"Aircraft Distribution - {airline}",
        template="plotly_dark"
    )

    st.plotly_chart(fig7, use_container_width=True)


with tab2:

    aircraft = st.selectbox(
        "Choose Aircraft Type",
        sorted(filtered["AircraftType"].unique()),
        key="aircraft_select"
    )

    aircraft_data = filtered[
        filtered["AircraftType"] == aircraft
    ]

    airline_comparison = (
        aircraft_data.groupby("ParentAirline")["Current"]
        .sum()
        .reset_index()
        .sort_values("Current", ascending=False)
    )

    fig8 = px.bar(
        airline_comparison,
        x="ParentAirline",
        y="Current",
        title=f"{aircraft} - Airline Comparison",
        template="plotly_dark"
    )

    fig8.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig8, use_container_width=True)


with tab3:

    region = st.selectbox(
        "Choose Region",
        sorted(filtered["Region"].unique()),
        key="region_select"
    )

    region_data = filtered[
        filtered["Region"] == region
    ]

    regional_airlines = (
        region_data.groupby("ParentAirline")["Current"]
        .sum()
        .reset_index()
        .sort_values("Current", ascending=False)
    )

    fig9 = px.bar(
        regional_airlines,
        x="ParentAirline",
        y="Current",
        title=f"Airline Distribution - {region}",
        template="plotly_dark"
    )

    fig9.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(fig9, use_container_width=True)


# --------------------------------
# PIVOT TABLES
# --------------------------------

st.divider()

st.subheader("📋 Fleet Pivot Tables")

pivot1 = pd.pivot_table(
    filtered,
    index="AircraftType",
    columns="Region",
    values="Current",
    aggfunc="sum",
    fill_value=0,
    margins=True
)

with st.expander("View Aircraft vs Region Pivot Table"):

    st.dataframe(
        pivot1,
        use_container_width=True
    )


# --------------------------------
# DOWNLOAD DATA
# --------------------------------

st.divider()

st.subheader("📥 Export Data")

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Fleet Data",
    data=csv,
    file_name="global_fleet_analysis.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")

st.caption("Global Fleet Analytics | Built with Python, Pandas, Streamlit and Plotly")
