import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(layout="wide", page_title="Startup Analysis by Wajid")


# ----------------------------
# Data Loading
# ----------------------------
@st.cache_data(show_spinner=False)
def load_data():
    possible_paths = [
        Path("Indian_startup_cleaned.csv"),
        Path(__file__).with_name("Indian_startup_cleaned.csv"),
    ]

    csv_path = None
    for p in possible_paths:
        if p.exists():
            csv_path = p
            break

    if csv_path is None:
        raise FileNotFoundError(
            "Indian_startup_cleaned.csv not found. Keep the CSV in the same folder as app.py."
        )

    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.month
    df["year"] = df["date"].dt.year
    return df


df = load_data()


# ----------------------------
# Helper Functions
# ----------------------------
def get_startup_df(startup_name: str) -> pd.DataFrame:
    return df[df["startup"] == startup_name].copy()


def get_investor_df(investor_name: str) -> pd.DataFrame:
    mask = df["invester"].astype(str).str.contains(investor_name, case=False, regex=False, na=False)
    return df[mask].copy()


def split_investors(series: pd.Series) -> pd.Series:
    return (
        series.dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
        .replace("", pd.NA)
        .dropna()
    )


def format_cr(value):
    try:
        return f"{value:.2f} Cr"
    except Exception:
        return value


# ----------------------------
# Overall Analysis
# ----------------------------
def load_overall_analysis():
    col1, col2 = st.columns(2)
    with col1:
        total = round(df["amount"].sum(), 2)
        st.metric("Total Investment done in Indian Startup", f"{total} Cr")

    with col2:
        max_row = df.loc[df["amount"].idxmax(), ["startup", "amount"]]
        st.metric("Highest Single Funding", f"{max_row['startup']}", f"{round(max_row['amount'], 2)} Cr")

    col1, col2 = st.columns(2)
    with col1:
        mean = round(df.groupby("startup")["amount"].sum().mean(), 2)
        st.metric("Average Investment done in Indian Startup", f"{mean} Cr")

    with col2:
        count = df["startup"].nunique()
        st.metric("Total number of Indian Startups", str(count))

    st.header("MoM Graph")
    selected_option = st.selectbox("Select type", ["Total", "Count"], key="overall_mom_type")

    if selected_option == "Total":
        temp_df = df.groupby(["year", "month"])["amount"].sum().reset_index()
        y_col = "amount"
        title = "Month-on-Month Total Funding"
    else:
        temp_df = df.groupby(["year", "month"])["amount"].count().reset_index()
        y_col = "amount"
        title = "Month-on-Month Funding Count"

    temp_df["x-axis"] = temp_df["month"].astype(str) + "-" + temp_df["year"].astype(str)

    fig = px.line(
        temp_df,
        x="x-axis",
        y=y_col,
        markers=True,
        title=title,
    )
    fig.update_layout(xaxis_title="Month-Year", yaxis_title=selected_option)
    st.plotly_chart(fig, use_container_width=True)


# ----------------------------
# Investor Analysis
# ----------------------------
def load_investor_details(investor):
    investor_df = get_investor_df(investor)

    if investor_df.empty:
        st.warning("No data found for this investor.")
        return

    st.title(investor)

    recent_df = investor_df.sort_values(by="date", ascending=False).head(5)[
        ["date", "startup", "SubVertical", "city", "round", "amount"]
    ]
    st.subheader("Most Recent Investments")
    st.dataframe(recent_df, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        big_series = (
            investor_df.groupby("startup")["amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )
        st.subheader("Biggest Investments")
        fig = px.bar(big_series, x="startup", y="amount", title="Top Startup Investments")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        vertical_series = (
            investor_df.groupby("industry")["amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )
        st.subheader("Industry wise Investment")
        fig = px.pie(vertical_series, names="industry", values="amount", title="Industry Allocation")
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        round_series = (
            investor_df.groupby("round")["amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )
        st.subheader("Stage wise Investment")
        fig = px.pie(round_series, names="round", values="amount", title="Stage Allocation")
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        city_series = (
            investor_df.groupby("city")["amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
        )
        st.subheader("City wise Investment")
        fig = px.pie(city_series, names="city", values="amount", title="City Allocation")
        st.plotly_chart(fig, use_container_width=True)

    year_series = (
        investor_df.groupby("year")["amount"]
        .sum()
        .sort_index()
        .reset_index()
    )
    st.subheader("Year-on-Year Investment")
    fig = px.line(year_series, x="year", y="amount", markers=True, title="Yearly Investment Trend")
    st.plotly_chart(fig, use_container_width=True)


# ----------------------------
# Startup Analysis
# ----------------------------
def load_startup_details(startup):
    startup_df = get_startup_df(startup)

    if startup_df.empty:
        st.warning("No data found for this startup.")
        return

    startup_df = startup_df.sort_values(by="date").reset_index(drop=True)

    st.title(startup.upper())

    # 1. Startup Overview
    st.subheader("1. Startup Overview")
    first_date = startup_df["date"].min().date()
    latest_date = startup_df["date"].max().date()
    active_days = (startup_df["date"].max() - startup_df["date"].min()).days
    active_years = active_days / 365.25 if active_days else 0

    total_amount = round(startup_df["amount"].sum(), 2)
    total_rounds = len(startup_df)
    avg_funding = round(startup_df["amount"].mean(), 2)
    industry = startup_df["industry"].iloc[0]
    city = startup_df["city"].iloc[0]
    latest_round = startup_df.sort_values(by="date", ascending=True)["round"].iloc[-1]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Funding Raised", f"{total_amount} Cr")
        st.metric("Number of Funding Rounds", total_rounds)
    with col2:
        st.metric("First Funding Date", str(first_date))
        st.metric("Latest Funding Date", str(latest_date))
    with col3:
        st.metric("Industry", str(industry))
        st.metric("City", str(city))

    col4, col5, col6 = st.columns(3)
    with col4:
        st.metric("Average Funding per Round", f"{avg_funding} Cr")
    with col5:
        st.metric("Active Duration", f"{active_years:.2f} years")
    with col6:
        st.metric("Latest Round", str(latest_round))

    st.divider()

    # 2. Funding Timeline
    st.subheader("2. Funding Timeline")
    timeline_df = startup_df[["date", "amount", "round", "invester"]].copy()
    timeline_fig = px.line(
        timeline_df,
        x="date",
        y="amount",
        markers=True,
        title="Funding Timeline",
        hover_data={"round": True, "invester": True, "date": True, "amount": True},
    )
    timeline_fig.update_layout(xaxis_title="Date", yaxis_title="Funding Amount (Cr)")
    st.plotly_chart(timeline_fig, use_container_width=True)

    st.divider()

    # 3. Round-wise Breakdown
    st.subheader("3. Round-wise Breakdown")
    round_df = (
        startup_df.groupby("round")["amount"]
        .sum()
        .sort_values(ascending=True)
        .reset_index()
    )

    round_count_df = (
        startup_df.groupby("round")["amount"]
        .count()
        .sort_values(ascending=True)
        .reset_index()
        .rename(columns={"amount": "count"})
    )

    col1, col2 = st.columns(2)
    with col1:
        round_fig = px.bar(
            round_df,
            x="amount",
            y="round",
            orientation="h",
            title="Funding Amount by Round",
        )
        round_fig.update_layout(xaxis_title="Funding Amount (Cr)", yaxis_title="Round")
        st.plotly_chart(round_fig, use_container_width=True)

    with col2:
        count_fig = px.bar(
            round_count_df,
            x="count",
            y="round",
            orientation="h",
            title="Number of Deals by Round",
        )
        count_fig.update_layout(xaxis_title="No. of Deals", yaxis_title="Round")
        st.plotly_chart(count_fig, use_container_width=True)

    st.divider()

    # 4. Investor Network
    st.subheader("4. Investor Network")
    investor_list = split_investors(startup_df["invester"])
    if investor_list.empty:
        st.info("No investor names found for this startup.")
    else:
        investor_counts = investor_list.value_counts().reset_index()
        investor_counts.columns = ["Investor", "Count"]

        investor_amount_df = startup_df.assign(
            investor_split=startup_df["invester"].astype(str).str.split(",")
        ).explode("investor_split")
        investor_amount_df["investor_split"] = investor_amount_df["investor_split"].astype(str).str.strip()
        investor_amount_df = investor_amount_df[investor_amount_df["investor_split"] != ""]

        investor_amounts = (
            investor_amount_df.groupby("investor_split")["amount"]
            .sum()
            .sort_values(ascending=False)
            .reset_index()
            .rename(columns={"investor_split": "Investor", "amount": "Total Amount"})
        )

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Investors involved**")
            st.dataframe(investor_counts.head(10), use_container_width=True)

        with col2:
            st.markdown("**Top investors by amount**")
            inv_fig = px.bar(
                investor_amounts.head(10),
                x="Total Amount",
                y="Investor",
                orientation="h",
                title="Top Investors by Funding Amount",
            )
            st.plotly_chart(inv_fig, use_container_width=True)

    st.divider()

    # 5. Outperforming its Category
    st.subheader("5. Is this startup outperforming its category?")

    industry_df = df[df["industry"] == industry].copy()

    startup_total = startup_df["amount"].sum()
    startup_rounds = len(startup_df)
    startup_avg = startup_df["amount"].mean()

    industry_startup_totals = industry_df.groupby("startup")["amount"].sum()
    industry_startup_round_counts = industry_df.groupby("startup")["round"].count()
    industry_avg_total = industry_startup_totals.mean()
    industry_avg_rounds = industry_startup_round_counts.mean()
    industry_avg_round_amount = industry_df["amount"].mean()

    total_ratio = startup_total / industry_avg_total if industry_avg_total else None
    rounds_ratio = startup_rounds / industry_avg_rounds if industry_avg_rounds else None
    avg_ratio = startup_avg / industry_avg_round_amount if industry_avg_round_amount else None

    comp_col1, comp_col2, comp_col3 = st.columns(3)
    with comp_col1:
        st.metric(
            "Funding vs Industry Avg",
            f"{startup_total:.2f} Cr",
            f"{((startup_total - industry_avg_total) / industry_avg_total * 100):.1f}%"
            if industry_avg_total
            else None,
        )
    with comp_col2:
        st.metric(
            "Rounds vs Industry Avg",
            f"{startup_rounds}",
            f"{((startup_rounds - industry_avg_rounds) / industry_avg_rounds * 100):.1f}%"
            if industry_avg_rounds
            else None,
        )
    with comp_col3:
        st.metric(
            "Avg Round Size vs Industry Avg",
            f"{startup_avg:.2f} Cr",
            f"{((startup_avg - industry_avg_round_amount) / industry_avg_round_amount * 100):.1f}%"
            if industry_avg_round_amount
            else None,
        )

    if total_ratio is not None and rounds_ratio is not None and avg_ratio is not None:
        if total_ratio >= 1 and rounds_ratio >= 1 and avg_ratio >= 1:
            st.success("This startup is outperforming its category on funding strength, activity, and average round size.")
        elif total_ratio >= 1 or rounds_ratio >= 1 or avg_ratio >= 1:
            st.info("This startup is outperforming its category in at least one area.")
        else:
            st.warning("This startup is below its category average on the key comparison metrics.")

    compare_df = pd.DataFrame(
        {
            "Metric": ["Total Funding", "Number of Rounds", "Avg Funding per Round"],
            "Startup": [startup_total, startup_rounds, startup_avg],
            "Industry Average": [industry_avg_total, industry_avg_rounds, industry_avg_round_amount],
        }
    )

    compare_fig = go.Figure()
    compare_fig.add_trace(go.Bar(name="Startup", x=compare_df["Metric"], y=compare_df["Startup"]))
    compare_fig.add_trace(go.Bar(name="Industry Average", x=compare_df["Metric"], y=compare_df["Industry Average"]))
    compare_fig.update_layout(
        barmode="group",
        title="Startup vs Industry Comparison",
        xaxis_title="Metric",
        yaxis_title="Value",
    )
    st.plotly_chart(compare_fig, use_container_width=True)


# ----------------------------
# Sidebar Navigation
# ----------------------------
st.sidebar.title("Startup Funding Analysis")
option = st.sidebar.selectbox("Select one", ["Overall Analysis", "Startup", "Investor"])

if option == "Overall Analysis":
    st.title("Overall Analysis")
    load_overall_analysis()

elif option == "Startup":
    startups = sorted(df["startup"].dropna().unique().tolist())
    selected_startup = st.sidebar.selectbox("Select Startup", startups)
    btn3 = st.sidebar.button("Find Startup Details")
    if btn3:
        st.title("Startup Analysis")
        load_startup_details(selected_startup)

else:
    investors = split_investors(df["invester"]).unique().tolist()
    selected_investor = st.sidebar.selectbox("Select Investor", sorted(investors))
    btn2 = st.sidebar.button("Find Investor Details")
    if btn2:
        st.title("Investor Analysis")
        load_investor_details(selected_investor)