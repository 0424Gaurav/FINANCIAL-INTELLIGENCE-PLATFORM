from __future__ import annotations

import plotly.express as px
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials


def render(year: int) -> None:
    st.title("Sector Analysis")
    companies = get_companies()
    sector = st.selectbox("Sector", sorted(companies["sector"].unique()))
    sector_companies = companies[companies["sector"] == sector]
    financials = get_financials(year=year).merge(sector_companies, on="company_id", how="inner", suffixes=("_fin", ""))

    if sector_companies.empty:
        st.warning("No companies found for selected sector.")
        return

    fig = px.scatter(
        financials,
        x="revenue",
        y="roe_percentage",
        size="market_cap_cr",
        color="sub_sector",
        hover_name="company_name",
        title="Sector Bubble Chart",
        height=550,
    )
    st.plotly_chart(fig, use_container_width=True)

    median_kpis = financials.groupby("sub_sector")[['roe_percentage', 'price_earnings']].median().reset_index()
    median_kpis = median_kpis.rename(columns={"roe_percentage": "Median ROE", "price_earnings": "Median P/E"})
    st.markdown("### Sector Median KPIs")
    st.dataframe(median_kpis.fillna("N/A"))
