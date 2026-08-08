# Sprint 4 — Streamlit Dashboard + Valuation

## Overview
This sprint implements a Streamlit dashboard with eight screens and a valuation module that exports `valuation_summary.xlsx` and `valuation_flags.csv`.

## Run Instructions

1. Open a terminal in `e:/bluestocks2/project2/sprint4`
2. Install dependencies:
   ```powershell
   e:/bluestocks2/.venv/Scripts/python.exe -m pip install streamlit pandas openpyxl
   ```
3. Generate demo data:
   ```powershell
   e:/bluestocks2/.venv/Scripts/python.exe src/dashboard/utils/generate_demo_data.py
   ```
4. Run the dashboard:
   ```powershell
   e:/bluestocks2/.venv/Scripts/python.exe -m streamlit run src/dashboard/app.py
   ```
5. Generate valuation outputs:
   ```powershell
   e:/bluestocks2/.venv/Scripts/python.exe src/analytics/valuation.py
   ```

## Files

- `src/dashboard/app.py` — Streamlit multi-page dashboard entry point
- `pages/page_01_home.py` — Home screen
- `pages/page_02_profile.py` — Company Profile screen
- `pages/page_03_screener.py` — Screener screen with filters and CSV download
- `pages/page_04_peers.py` — Peer comparison screen
- `pages/page_05_trends.py` — Trend analysis screen
- `pages/page_06_sectors.py` — Sector analysis screen
- `pages/page_07_capital.py` — Capital allocation treemap screen
- `pages/page_08_reports.py` — Annual report links screen
- `src/dashboard/utils/db.py` — cached data loader functions
- `src/analytics/valuation.py` — valuation engine and export logic
- `data/` — generated datasets for dashboard and valuation
- `output/` — exported valuation files

## Output

- `output/valuation_summary.xlsx`
- `output/valuation_flags.csv`

## Notes

- The demo data generator creates a synthetic dataset of 92 companies with financial history.
- The Streamlit app is designed to run from the `project2/sprint4` directory.
