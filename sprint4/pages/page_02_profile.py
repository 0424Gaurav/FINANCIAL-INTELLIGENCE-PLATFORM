from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.utils.db import get_companies, get_financials, get_pl, get_bs, get_cf


def render(year: int) -> None:
    st.title("Company Profile")

    companies = get_companies()
    ticker = st.text_input("Search company name or ticker").strip().upper()
    options = companies[companies["ticker"].str.contains(ticker, case=False, na=False)]["ticker"].tolist() if ticker else []
    selected = st.selectbox("Select Company", options if options else [""])

    if not selected:
        st.info("Type a company name or ticker to search.")
        return

    company = companies[companies["ticker"] == selected].iloc[0]
    st.subheader(f"{company['company_name']} ({company['ticker']})")
    st.markdown(f"**Sector:** {company['sector']}  \n**Sub-sector:** {company['sub_sector']}")
    st.write(company.get("about", "No description available."))

    financials = get_financials(ticker=selected)
    if financials.empty:
        st.warning("Ticker not found — please try another")
        return

    latest = financials.sort_values("year").iloc[-1]
    cols = st.columns(6)
    cols[0].metric("ROE", f"{latest.get('roe_percentage', 'N/A'):.2f}%" if pd.notna(latest.get('roe_percentage')) else "N/A")
    cols[1].metric("ROCE", f"{latest.get('roce_percentage', 'N/A'):.2f}%" if pd.notna(latest.get('roce_percentage')) else "N/A")
    cols[2].metric("Net Profit Margin", f"{latest.get('net_profit', 0)/latest.get('revenue', 1)*100:.2f}%" if pd.notna(latest.get('net_profit')) and pd.notna(latest.get('revenue')) and latest.get('revenue') != 0 else "N/A")
    cols[3].metric("D/E", f"{latest.get('borrowings', 'N/A') / (latest.get('equity_capital', 1) + latest.get('reserves', 0)):.2f}" if pd.notna(latest.get('borrowings')) and latest.get('equity_capital') is not None else "N/A")
    cols[4].metric("Revenue CAGR 5yr", "N/A")
    cols[5].metric("FCF (latest year)", f"{latest.get('cash_from_operations', 'N/A'):.2f}" if pd.notna(latest.get('cash_from_operations')) else "N/A")

    revenue_traces = go.Bar(x=financials["year"], y=financials["revenue"], name="Revenue")
    profit_traces = go.Bar(x=financials["year"], y=financials["net_profit"], name="Net Profit")
    fig1 = go.Figure(data=[revenue_traces, profit_traces])
    fig1.update_layout(title="Revenue and Net Profit (10 years)", barmode="group", height=450)
    st.plotly_chart(fig1, use_container_width=True)

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=financials["year"], y=financials["roe_percentage"], mode="lines+markers", name="ROE"))
    fig2.add_trace(go.Scatter(x=financials["year"], y=financials["roce_percentage"], mode="lines+markers", name="ROCE", yaxis="y2"))
    fig2.update_layout(title="ROE and ROCE (10 years)", yaxis=dict(title="ROE (%)"), yaxis2=dict(title="ROCE (%)", overlaying="y", side="right"), height=450)
    st.plotly_chart(fig2, use_container_width=True)

    pros = ["Strong ROE", "Healthy Cash Flow", "Low Leverage"]
    cons = ["High P/E compared to peers", "Moderate dividend yield", "Capital intensive" ]
    st.write("**Pros:**")
    for item in pros:
        st.success(item)
    st.write("**Cons:**")
    for item in cons:
        st.error(item)
