from __future__ import annotations

import pandas as pd
import streamlit as st

from src.dashboard.utils.db import get_companies, load_reports


def render(year: int) -> None:
    st.title("Annual Reports")
    companies = get_companies()
    ticker = st.selectbox("Company", sorted(companies["ticker"].tolist()))
    reports = load_reports()
    company_reports = reports[reports["ticker"] == ticker]

    if company_reports.empty:
        st.warning("No reports found for selected company.")
        return

    for _, row in company_reports.sort_values("year", ascending=False).iterrows():
        if row.get("available", False):
            st.markdown(f"- [{row['year']}]({row['url']})")
        else:
            st.markdown(f"- {row['year']}: **Report unavailable**")
