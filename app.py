import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Page Configuration
st.set_page_config(
    page_title="Unemployment Analysis",
    page_icon="📊",
    layout="wide"
)

# Title
st.title("📊 Unemployment Analysis in India")
st.subheader("Analysis of Unemployment Rate and COVID-19 Impact")

st.write(
    "This dashboard analyses unemployment trends "
    "in India using the Kaggle datasets."
)

# Load Datasets
@st.cache_data
def load_data():

    df1 = pd.read_csv("Unemployment in India.csv")
    df2 = pd.read_csv("Unemployment_Rate_upto_11_2020.csv")

    df1["Dataset Source"] = "Unemployment in India"
    df2["Dataset Source"] = "Unemployment Rate upto 11-2020"

    df = pd.concat([df1, df2], ignore_index=True)

    # Clean Column Names
    df.columns = (
        df.columns.str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    # Remove Duplicates
    df = df.drop_duplicates()

    # Clean Text Columns
    for col in ["Region", "Area", "Frequency"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # Convert Numeric Columns
    numeric_columns = [
        "Estimated Unemployment Rate (%)",
        "Estimated Employed",
        "Estimated Labour Participation Rate (%)"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert Date
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(
            df["Date"],
            dayfirst=True,
            errors="coerce"
        )

    # Remove Rows Without Required Data
    required = [
        "Region",
        "Date",
        "Estimated Unemployment Rate (%)"
    ]

    df = df.dropna(subset=required)

    return df


df = load_data()

# Sidebar Filters
st.sidebar.header("Dashboard Filters")

regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())

selected_region = st.sidebar.selectbox(
    "Select State / Region",
    regions
)

filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["Region"] == selected_region
    ]

if "Area" in filtered_df.columns:
    areas = ["All"] + sorted(
        filtered_df["Area"].dropna().unique().tolist()
    )

    selected_area = st.sidebar.selectbox(
        "Select Area",
        areas
    )

    if selected_area != "All":
        filtered_df = filtered_df[
            filtered_df["Area"] == selected_area
        ]

# Dashboard Metrics
st.header("Unemployment Statistics")

avg_rate = filtered_df[
    "Estimated Unemployment Rate (%)"
].mean()

max_rate = filtered_df[
    "Estimated Unemployment Rate (%)"
].max()

min_rate = filtered_df[
    "Estimated Unemployment Rate (%)"
].min()

col1, col2, col3 = st.columns(3)

col1.metric("Average Unemployment Rate", f"{avg_rate:.2f}%")
col2.metric("Highest Unemployment Rate", f"{max_rate:.2f}%")
col3.metric("Lowest Unemployment Rate", f"{min_rate:.2f}%")

st.divider()

# Dataset Overview
st.header("Dataset Overview")

st.write("Total Records:", len(filtered_df))
st.write("Total Regions:", filtered_df["Region"].nunique())

st.dataframe(filtered_df, use_container_width=True)

# Unemployment Trend
st.header("Unemployment Rate Over Time")

trend = (
    filtered_df.groupby("Date")[
        "Estimated Unemployment Rate (%)"
    ].mean().sort_index()
)

st.line_chart(trend)

# State-wise Analysis
st.header("State-wise Unemployment Analysis")

state_data = (
    filtered_df.groupby("Region")[
        "Estimated Unemployment Rate (%)"
    ].mean().sort_values(ascending=False)
)

fig, ax = plt.subplots(figsize=(12, 6))

sns.barplot(
    x=state_data.values,
    y=state_data.index,
    ax=ax
)

ax.set_title("Average Unemployment Rate by State")
ax.set_xlabel("Unemployment Rate (%)")
ax.set_ylabel("State")

st.pyplot(fig)
plt.close(fig)

# COVID-19 Impact Analysis
st.header("COVID-19 Impact Analysis")

lockdown_date = pd.Timestamp("2020-03-25")

before_covid = filtered_df[
    filtered_df["Date"] < lockdown_date
]

during_covid = filtered_df[
    filtered_df["Date"] >= lockdown_date
]

before_rate = before_covid[
    "Estimated Unemployment Rate (%)"
].mean()

during_rate = during_covid[
    "Estimated Unemployment Rate (%)"
].mean()

col1, col2 = st.columns(2)

col1.metric(
    "Average Before Lockdown",
    f"{before_rate:.2f}%"
)

col2.metric(
    "Average During / After Lockdown",
    f"{during_rate:.2f}%"
)

covid_comparison = pd.DataFrame({
    "Period": ["Before Lockdown", "During / After Lockdown"],
    "Unemployment Rate": [before_rate, during_rate]
})

st.bar_chart(
    covid_comparison.set_index("Period")
)

# Data Cleaning Information
st.header("Data Quality Information")

st.write("Missing Values:")
st.dataframe(df.isnull().sum(), use_container_width=True)

st.write("Duplicate Rows:", df.duplicated().sum())

# Final Conclusion
st.header("Project Conclusion")

st.write("""
This project analyses unemployment trends in India.
It examines unemployment rates across different states,
identifies changes over time and compares unemployment
levels before and after the COVID-19 lockdown period.

The dashboard helps users understand unemployment
patterns through data analysis and visualizations.
""")

st.success("Unemployment Analysis Dashboard Completed!")