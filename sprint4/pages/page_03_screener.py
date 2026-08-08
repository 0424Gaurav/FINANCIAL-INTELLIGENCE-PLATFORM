from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials

PRESETS = {
    "Quality": {"roe_min": 15, "de_max": 1.0, "fcf_min": 0, "pe_max": 25, "pb_max": 5, "dividend_yield_min": 1.5},
    "Value": {"pe_max": 18, "pb_max": 3, "de_max": 2.0, "fcf_min": 0, "dividend_yield_min": 1.0},
    "Growth": {"revenue_cagr_min": 10, "pat_cagr_min": 10, "roe_min": 12, "pe_max": 30},
    "Dividend": {"dividend_yield_min": 2.0, "pe_max": 28, "pb_max": 4},
    "Debt-Free": {"de_max": 0.5, "fcf_min": 0, "interest_coverage_min": 5},
    "Turnaround": {"roe_min": 0, "pat_cagr_min": 5, "de_max": 3.0, "pe_max": 35},
}


def render(year: int) -> None:
    st.title("Screener")
    financials = get_financials(year=year)
    companies = get_companies()
    merged = financials.merge(companies, on="company_id", how="left", suffixes=("", "_comp"))
    for col in ["ticker", "company_name", "sector", "market_cap_cr"]:
        comp_col = f"{col}_comp"
        if col not in merged.columns and comp_col in merged.columns:
            merged[col] = merged[comp_col]
        elif comp_col in merged.columns:
            merged[col] = merged[col].fillna(merged[comp_col])

    merged = merged.drop(columns=[
        f"{col}_comp"
        for col in ["ticker", "company_name", "sector", "market_cap_cr"]
        if f"{col}_comp" in merged.columns
    ], errors="ignore")

    visible_cols = [
        "company_id",
        "company_name",
        "ticker",
        "sector",
        "price_earnings",
        "price_to_book",
        "debt_to_equity",
        "roe_percentage",
        "dividend_yield_pct",
        "cash_from_operations",
    ]
    for col in visible_cols:
        if col not in merged.columns:
            merged[col] = None

    st.sidebar.header("Filters")
    roe_min = st.sidebar.slider("ROE min", 0.0, 30.0, 10.0)
    de_max = st.sidebar.slider("D/E max", 0.0, 5.0, 2.0)
    fcf_min = st.sidebar.slider("FCF min", -100.0, 500.0, 0.0)
    revenue_cagr_min = st.sidebar.slider("Revenue CAGR min", -20.0, 40.0, 5.0)
    pat_cagr_min = st.sidebar.slider("PAT CAGR min", -20.0, 40.0, 5.0)
    opm_min = st.sidebar.slider("OPM min", 0.0, 40.0, 10.0)
    pe_max = st.sidebar.slider("P/E max", 0.0, 60.0, 30.0)
    pb_max = st.sidebar.slider("P/B max", 0.0, 10.0, 5.0)
    dividend_yield_min = st.sidebar.slider("Dividend Yield min", 0.0, 5.0, 1.0)
    icr_min = st.sidebar.slider("ICR min", 0.0, 20.0, 3.0)

    st.sidebar.write("### Presets")
    for name, values in PRESETS.items():
        if st.sidebar.button(name):
            st.session_state["preset_name"] = name
            st.experimental_rerun()

    if st.session_state.get("preset_name") in PRESETS:
        preset = PRESETS[st.session_state["preset_name"]]
        roe_min = preset.get("roe_min", roe_min)
        de_max = preset.get("de_max", de_max)
        fcf_min = preset.get("fcf_min", fcf_min)
        pe_max = preset.get("pe_max", pe_max)
        pb_max = preset.get("pb_max", pb_max)
        dividend_yield_min = preset.get("dividend_yield_min", dividend_yield_min)
        icr_min = preset.get("interest_coverage_min", icr_min)

    def safe_ratio(num, den):
        try:
            return float(num) / float(den) if float(den) != 0 else None
        except Exception:
            return None

    previous_year = year - 1
    historical = get_financials(year=previous_year)
    prev_data = historical[["company_id", "revenue", "net_profit"]].rename(
        columns={"revenue": "revenue_prev", "net_profit": "net_profit_prev"}
    )
    merged = merged.merge(prev_data, on="company_id", how="left")
    merged["revenue_cagr_pct"] = merged.apply(
        lambda row: safe_ratio(row["revenue"] - row["revenue_prev"], row["revenue_prev"]) * 100
        if pd.notna(row["revenue_prev"]) and row["revenue_prev"] != 0
        else None,
        axis=1,
    )
    merged["pat_cagr_pct"] = merged.apply(
        lambda row: safe_ratio(row["net_profit"] - row["net_profit_prev"], row["net_profit_prev"]) * 100
        if pd.notna(row["net_profit_prev"]) and row["net_profit_prev"] != 0
        else None,
        axis=1,
    )

    filters = (
        (merged["roe_percentage"] >= roe_min)
        & (merged["debt_to_equity"] <= de_max)
        & (merged["cash_from_operations"] >= fcf_min)
        & (merged["price_earnings"] <= pe_max)
        & (merged["price_to_book"] <= pb_max)
        & (merged["dividend_yield_pct"] >= dividend_yield_min)
        & (merged["operating_profit"].fillna(0) / merged["revenue"].replace(0, pd.NA) * 100 >= opm_min)
        & (merged["interest_coverage"].fillna(0) >= icr_min)
        & (merged["revenue_cagr_pct"].fillna(-999) >= revenue_cagr_min)
        & (merged["pat_cagr_pct"].fillna(-999) >= pat_cagr_min)
    )
    filtered = merged[filters].copy()
    st.markdown(f"**{len(filtered)} companies match your filters**")

    visible_cols = [
        "company_id",
        "company_name",
        "ticker",
        "sector",
        "price_earnings",
        "price_to_book",
        "debt_to_equity",
        "roe_percentage",
        "dividend_yield_pct",
        "cash_from_operations",
    ]
    st.dataframe(filtered[visible_cols].fillna("N/A"))

    csv = filtered[visible_cols].to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", data=csv, file_name="screener_results.csv", mime="text/csv")
