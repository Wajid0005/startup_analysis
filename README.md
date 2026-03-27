# 🚀 Indian Startup Funding Analysis

**Language:** Python  
**Tools & Libraries:** Streamlit · Pandas · Plotly Express · Plotly Graph Objects

---

A data-driven dashboard to explore Indian startup funding trends. Analyse investments by startup, investor, industry, city, and funding round — all from a clean interactive interface.

---

## Features

**Overall Analysis** — Get a bird's-eye view of the entire Indian startup funding ecosystem, including total investment, highest single funding, average deal size, and a month-on-month trend chart.

**Startup Deep Dive** — Select any startup to see its full funding timeline, round-wise breakdown, investor network, and how it stacks up against the industry average.

**Investor Analysis** — Explore an investor's portfolio: recent deals, biggest bets, industry allocation, stage preferences, city distribution, and yearly investment trend.

---

## Getting Started

Place `Indian_startup_cleaned.csv` in the same folder as `app.py`, then run:

```bash
pip install streamlit pandas plotly
streamlit run app.py
```

---

## How the Data is Loaded

The app looks for the CSV file relative to the script location, parses dates, and caches the result so the dashboard stays fast.

```python
@st.cache_data(show_spinner=False)
def load_data():
    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["month"] = df["date"].dt.month
    df["year"]  = df["date"].dt.year
    return df
```

---

## Investor Search

Since multiple investors can back a single deal, their names are stored as a comma-separated string. This helper explodes them into individual entries for accurate analysis.

```python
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
```

---

## Startup vs Industry Benchmark

One of the standout features — each startup is automatically compared against the average of its own industry across three dimensions: total funding, number of rounds, and average round size.

```python
industry_avg_total  = industry_df.groupby("startup")["amount"].sum().mean()
industry_avg_rounds = industry_df.groupby("startup")["round"].count().mean()
industry_avg_round_amount = industry_df["amount"].mean()

total_ratio  = startup_total  / industry_avg_total
rounds_ratio = startup_rounds / industry_avg_rounds
avg_ratio    = startup_avg    / industry_avg_round_amount

if total_ratio >= 1 and rounds_ratio >= 1 and avg_ratio >= 1:
    st.success("Outperforming its category on all three metrics.")
elif total_ratio >= 1 or rounds_ratio >= 1 or avg_ratio >= 1:
    st.info("Outperforming in at least one area.")
else:
    st.warning("Below category average on all key metrics.")
```

---

## Project Structure

```
├── app.py
└── Indian_startup_cleaned.csv
```

---

*Built by Wajid*
