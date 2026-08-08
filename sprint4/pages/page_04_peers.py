from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_companies, get_peers


def render(year: int) -> None:
    st.title("Peer Comparison")
    companies = get_companies()
    groups = sorted(companies["peer_group"].unique())
    selected_group = st.selectbox("Peer Group", groups)
    company_tickers = companies[companies["peer_group"] == selected_group]["ticker"].tolist()
    selected_ticker = st.selectbox("Benchmark Company", company_tickers)

    group_df = get_peers(selected_group)
    benchmark = group_df[group_df["ticker"] == selected_ticker].iloc[0]
    metrics = [
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "net_profit_margin_pct",
        "price_earnings",
        "price_to_book",
        "dividend_yield_pct",
        "debt_to_equity",
        "interest_coverage",
    ]
    avg = group_df[metrics].mean().tolist()
    company_values = benchmark[metrics].tolist()
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(r=company_values, theta=metrics, fill="toself", name=selected_ticker)
    )
    fig.add_trace(
        go.Scatterpolar(r=avg, theta=metrics, fill="toself", name="Peer Average")
    )
    fig.update_layout(polar=dict(radialaxis=dict(visible=True)), showlegend=True, height=550)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Peer KPI Table")
    st.dataframe(group_df.fillna("N/A"))
