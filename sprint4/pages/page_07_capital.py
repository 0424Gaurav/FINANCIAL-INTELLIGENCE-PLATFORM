from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials


def render(year: int) -> None:
    st.title("Capital Allocation Map")
    companies = get_companies()
    financials = get_financials(year=year)
    merged = companies.merge(financials, on="company_id", how="left", suffixes=("", "_fin"))

    fig = px.treemap(
        merged,
        path=["capital_allocation_pattern", "company_name"],
        values="market_cap_cr",
        color="sector",
        title="Capital Allocation Treemap",
        height=650,
    )
    st.plotly_chart(fig, use_container_width=True)
    selected_pattern = st.selectbox("Pattern", sorted(merged["capital_allocation_pattern"].unique()))
    st.write(merged[merged["capital_allocation_pattern"] == selected_pattern][["company_name", "sector", "market_cap_cr"]].fillna("N/A"))
