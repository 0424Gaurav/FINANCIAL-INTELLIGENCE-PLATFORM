from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.dashboard.utils.db import get_companies

PAGE_DESCRIPTIONS = {
    "Home": "Summary KPIs, sector breakdown and top-quality companies.",
    "Profile": "Company profile, financial trends, and investor pros/cons.",
    "Screener": "Filter companies with sliders and export results to CSV.",
    "Peers": "Compare companies with peer group radar and KPI table.",
    "Trends": "Trend analysis for multiple financial metrics over time.",
    "Sectors": "Sector bubble chart and median KPI bar visualization.",
    "Capital": "Capital allocation treemap by company pattern.",
    "Reports": "Annual report links by company with availability status.",
}


def main() -> None:
    st.set_page_config(
        page_title="Nifty 100 Analytics",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.sidebar.title("Nifty 100 Analytics")
    st.sidebar.markdown("Explore company fundamentals, peers, sector trends, valuation flags, and reports.")
    page = st.sidebar.selectbox("Navigate", list(PAGE_DESCRIPTIONS.keys()))

    st.sidebar.markdown("---")
    year = st.sidebar.selectbox("Select Year", [year for year in range(2019, 2025)], index=5)
    st.sidebar.markdown(f"**Selected year:** {year}")

    if page == "Home":
        from pages import page_01_home

        page_01_home.render(year)
    elif page == "Profile":
        from pages import page_02_profile

        page_02_profile.render(year)
    elif page == "Screener":
        from pages import page_03_screener

        page_03_screener.render(year)
    elif page == "Peers":
        from pages import page_04_peers

        page_04_peers.render(year)
    elif page == "Trends":
        from pages import page_05_trends

        page_05_trends.render(year)
    elif page == "Sectors":
        from pages import page_06_sectors

        page_06_sectors.render(year)
    elif page == "Capital":
        from pages import page_07_capital

        page_07_capital.render(year)
    elif page == "Reports":
        from pages import page_08_reports

        page_08_reports.render(year)


if __name__ == "__main__":
    main()
