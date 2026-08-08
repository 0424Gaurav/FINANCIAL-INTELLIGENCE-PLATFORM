# Sprint 2 Ratio Engine

## Overview

This sprint implements the financial ratio engine and output pipeline for company-year KPI computation.

## Structure

- `src/analytics/ratios.py`: profitability, leverage, efficiency ratios
- `src/analytics/cagr.py`: CAGR engine and edge-case flags
- `src/analytics/cashflow_kpis.py`: FCF, CFO quality, CapEx intensity, conversion rate, capital allocation pattern
- `src/analytics/engine.py`: build KPI dataset, save SQLite, save output files
- `tests/kpi/`: unit tests for formula behavior
- `db/schema.sql`: SQLite schema for `financial_ratios`
- `run_sprint2.py`: runner script to populate DB and CSV outputs

## Usage

1. Install dependencies:

```bash
pip install pandas pytest
```

2. Run the ratio engine:

```bash
e:/bluestocks2/.venv/Scripts/python.exe run_sprint2.py --input path/to/company_year_data.csv
```

3. Outputs:

- `sprint2.db` with `financial_ratios` table
- `output/capital_allocation.csv`
- `output/ratio_edge_cases.log`

## Tests

Run the KPI test suite:

```bash
cd project2/sprint2
 e:/bluestocks2/.venv/Scripts/python.exe -m pytest -q tests/kpi
```
