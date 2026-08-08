# Sprint 3 — Screener + Peer Engine

## Overview

This sprint implements the financial screener and peer percentile engine for the sprint3 package.

## Key Files

- `config/screener_config.yaml` — preset filter definitions and editable thresholds
- `src/screener/engine.py` — filter engine, threshold application, composite score calculation
- `src/analytics/peer.py` — peer percentile computation and SQLite persistence
- `run_sprint3.py` — runner for XLSX outputs and radar chart generation
- `db/schema.sql` — SQLite schema for `peer_percentiles`

## Requirements

Install dependencies in the workspace virtual environment:

```powershell
cd e:\bluestocks2\project2\sprint3
e:/bluestocks2/.venv/Scripts/python.exe -m pip install pandas openpyxl matplotlib pyyaml pytest
```

## Usage

### Run the Sprint 3 pipeline

```powershell
cd e:\bluestocks2\project2\sprint3
e:/bluestocks2/.venv/Scripts/python.exe run_sprint3.py --input path\to\financial_ratios.csv --peer-groups path\to\peer_groups.xlsx
```

### Output files

- `output/screener_output.xlsx`
- `output/peer_comparison.xlsx`
- `reports/radar_charts/*.png`
- `sprint3.db` with `peer_percentiles` table

## Testing

Run the unit tests:

```powershell
cd e:\bluestocks2\project2\sprint3
e:/bluestocks2/.venv/Scripts/python.exe -m pytest -q tests
```
