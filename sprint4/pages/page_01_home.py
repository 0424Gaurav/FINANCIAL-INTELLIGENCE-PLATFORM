from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials


def _format_tile(value: float | int | None, suffix: str = "") -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.2f}{suffix}"


def render(year: int) -> None:
    st.title("Home")

    companies = get_companies()
    financials = get_financials(year=year)
    latest = financials.copy()

    average_roe = latest["roe_percentage"].median()
    median_pe = latest["price_earnings"].median()
    median_de = latest["debt_to_equity"].median()
    total_companies = len(companies)
    def company_cagr(group: pd.DataFrame) -> float | None:
        if group.empty:
            return None
        start = group[group["year"] == group["year"].min()]["revenue"].iloc[0]
        end = group[group["year"] == group["year"].max()]["revenue"].iloc[0]
        periods = group["year"].max() - group["year"].min()
        if start <= 0 or periods == 0:
            return None
        return ((end / start) ** (1 / periods) - 1) * 100
    cagr_values = [company_cagr(g) for _, g in financials.groupby("company_id")]
    revenue_cagr = pd.Series([v for v in cagr_values if v is not None]).median() if cagr_values else None
    debt_free = latest[latest["borrowings"] == 0].shape[0]

    cols = st.columns(6)
    cols[0].metric("Average ROE", _format_tile(average_roe, "%"))
    cols[1].metric("Median P/E", _format_tile(median_pe))
    cols[2].metric("Median D/E", _format_tile(median_de))
    cols[3].metric("Total Companies", total_companies)
    cols[4].metric("Median Revenue CAGR 5yr", _format_tile(revenue_cagr, "%"))
    cols[5].metric("Debt-Free Companies", debt_free)

    st.markdown("---")
    sector_counts = companies["sector"].value_counts().reset_index()
    sector_counts.columns = ["sector", "count"]
    fig = px.pie(sector_counts, names="sector", values="count", hole=0.45, title="Sector Breakdown")
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Top 5 Companies by Composite Quality Score")
    quality = latest.copy()
    if "composite_quality_score" in quality.columns:
        top5 = quality.sort_values("composite_quality_score", ascending=False).head(5)
    else:
        top5 = quality.head(5)
    st.dataframe(top5[["company_id", "company_name", "sector", "price_earnings", "price_to_book", "market_cap_cr"]].fillna("N/A"))
