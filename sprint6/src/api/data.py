"""Read-only data access helpers for the API."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT.parent / "sprint4" / "data"
OUTPUT_DIR = ROOT / "output"


def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load the canonical company datasets."""
    return (pd.read_csv(DATA_DIR / "companies.csv"), pd.read_csv(DATA_DIR / "financials.csv"), pd.read_csv(DATA_DIR / "peers.csv"), pd.read_csv(DATA_DIR / "annual_reports.csv"), pd.read_excel(DATA_DIR / "market_cap.xlsx"))


def latest(financials: pd.DataFrame) -> pd.DataFrame:
    """Calculate latest-year ratios needed by API responses."""
    result = financials.sort_values("year").groupby("company_id", as_index=False).last().copy()
    result["debt_to_equity"] = result["borrowings"] / (result["equity_capital"] + result["reserves"])
    result["operating_profit_margin_pct"] = result["operating_profit"] / result["revenue"] * 100
    result["fcf"] = result["cash_from_operations"] - result["cash_from_investing"].abs()
    return result.replace({float("nan"): None})


def records(frame: pd.DataFrame) -> list[dict]:
    """Convert a DataFrame into JSON-safe API objects."""
    return frame.where(pd.notna(frame), None).to_dict(orient="records")
