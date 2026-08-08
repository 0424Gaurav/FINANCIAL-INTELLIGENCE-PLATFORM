from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials

METRICS = {
    "Revenue": "revenue",
    "Net Profit": "net_profit",
    "Operating Profit": "operating_profit",
    "ROE": "roe_percentage",
    "ROCE": "roce_percentage",
}


def render(year: int) -> None:
    st.title("Trend Analysis")
    companies = get_companies()
    ticker = st.selectbox("Company", sorted(companies["ticker"].tolist()))
    metric_names = st.multiselect("Metrics", list(METRICS.keys()), default=["Revenue", "Net Profit"])
    financials = get_financials(ticker=ticker)

    if financials.empty:
        st.warning("Ticker not found — please try another")
        return

    fig = go.Figure()
    for name in metric_names[:3]:
        column = METRICS[name]
        fig.add_trace(go.Scatter(x=financials["year"], y=financials[column], mode="lines+markers", name=name))
        annotations = []
        for idx, row in financials.iterrows():
            year = row["year"]
            value = row[column]
            prev = financials.loc[financials["year"] == year - 1, column]
            if not prev.empty and prev.iloc[0] != 0:
                pct = ((value - prev.iloc[0]) / abs(prev.iloc[0])) * 100
                annotations.append(
                    dict(x=year, y=value, text=f"{pct:.1f}%", showarrow=True, arrowhead=1, ax=0, ay=-20)
                )
        fig.update_layout(annotations=annotations)
    fig.update_layout(title="10-year Trend Analysis", height=550)
    st.plotly_chart(fig, use_container_width=True)
