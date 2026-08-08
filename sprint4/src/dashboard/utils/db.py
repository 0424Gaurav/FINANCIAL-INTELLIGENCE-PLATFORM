from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data"


def _resolve_path(filename: str) -> Path:
    return DATA_DIR / filename


@st.cache_data(ttl=600)
def load_companies() -> pd.DataFrame:
    path = _resolve_path("companies.csv")
    return pd.read_csv(path)


@st.cache_data(ttl=600)
def load_financials() -> pd.DataFrame:
    path = _resolve_path("financials.csv")
    df = pd.read_csv(path)
    return df


@st.cache_data(ttl=600)
def load_peers() -> pd.DataFrame:
    path = _resolve_path("peers.csv")
    return pd.read_csv(path)


@st.cache_data(ttl=600)
def load_reports() -> pd.DataFrame:
    path = _resolve_path("annual_reports.csv")
    return pd.read_csv(path)


@st.cache_data(ttl=600)
def load_valuation_data() -> pd.DataFrame:
    path = _resolve_path("market_cap.xlsx")
    df = pd.read_excel(path)
    return df


@st.cache_data(ttl=600)
def get_companies() -> pd.DataFrame:
    return load_companies()


@st.cache_data(ttl=600)
def get_sectors() -> list[str]:
    companies = get_companies()
    return sorted(companies["sector"].dropna().unique().tolist())


def _safe_ratio(numerator: float | int | None, denominator: float | int | None) -> float | None:
    if numerator is None or denominator is None:
        return None
    try:
        denominator = float(denominator)
        if denominator == 0:
            return None
        return float(numerator) / denominator
    except (TypeError, ValueError, ZeroDivisionError):
        return None


@st.cache_data(ttl=600)
def get_financials(ticker: str | None = None, year: int | None = None) -> pd.DataFrame:
    df = load_financials()
    df = df.copy()
    df["debt_to_equity"] = df.apply(
        lambda row: _safe_ratio(row["borrowings"], row["equity_capital"] + row["reserves"]), axis=1
    )
    df["interest_coverage"] = df.apply(
        lambda row: _safe_ratio(row["operating_profit"] + row["other_income"], row["interest"]), axis=1
    )
    df["net_profit_margin_pct"] = df.apply(
        lambda row: _safe_ratio(row["net_profit"], row["revenue"]) * 100, axis=1
    )
    if ticker is not None:
        df = df[df["ticker"].str.upper() == ticker.upper()]
    if year is not None:
        df = df[df["year"] == int(year)]
    return df.copy()


@st.cache_data(ttl=600)
def get_financials_all() -> pd.DataFrame:
    return get_financials()


@st.cache_data(ttl=600)
def get_pl(ticker: str, year: int | None = None) -> pd.DataFrame:
    df = get_financials(ticker=ticker, year=year)
    return df[["year", "revenue", "net_profit", "operating_profit", "price_earnings", "price_to_book", "dividend_yield_pct"]].copy()


@st.cache_data(ttl=600)
def get_bs(ticker: str, year: int | None = None) -> pd.DataFrame:
    df = get_financials(ticker=ticker, year=year)
    return df[["year", "equity_capital", "reserves", "borrowings", "total_assets", "total_debt"]].copy()


@st.cache_data(ttl=600)
def get_cf(ticker: str, year: int | None = None) -> pd.DataFrame:
    df = get_financials(ticker=ticker, year=year)
    return df[["year", "operating_activity", "investing_activity", "cash_from_operations", "cash_from_investing", "cash_from_financing"]].copy()


@st.cache_data(ttl=600)
def get_peers(group_name: str) -> pd.DataFrame:
    peers = load_peers()
    companies = get_companies()
    latest = get_financials_all().sort_values(["ticker", "year"]).groupby("ticker", as_index=False).last()
    merged = peers.merge(companies, on="company_id", how="left")
    merged = merged[merged["peer_group_name"] == group_name].copy()
    if merged.empty:
        return merged
    merged = merged.merge(latest, on=["company_id", "ticker"], how="left", suffixes=("", "_latest"))
    merged["debt_to_equity"] = merged.apply(
        lambda row: _safe_ratio(row["borrowings"], row["equity_capital"] + row["reserves"]), axis=1
    )
    merged["interest_coverage"] = merged.apply(
        lambda row: _safe_ratio(row["operating_profit"] + row["other_income"], row["interest"]), axis=1
    )
    merged["net_profit_margin_pct"] = merged.apply(
        lambda row: _safe_ratio(row["net_profit"], row["revenue"]) * 100, axis=1
    )
    merged = merged.rename(columns={
        "peer_group_name": "peer_group",
        "roe_percentage": "return_on_equity_pct",
        "roce_percentage": "return_on_capital_employed_pct",
    })
    return merged[
        [
            "company_id",
            "company_name",
            "ticker",
            "sector",
            "sub_sector",
            "peer_group",
            "market_cap_cr",
            "price_earnings",
            "price_to_book",
            "return_on_equity_pct",
            "return_on_capital_employed_pct",
            "net_profit_margin_pct",
            "debt_to_equity",
            "interest_coverage",
            "dividend_yield_pct",
        ]
    ].copy()


@st.cache_data(ttl=600)
def get_valuation(ticker: str | None = None) -> pd.DataFrame:
    df = load_valuation_data()
    if ticker is not None and "ticker" in df.columns:
        return df[df["ticker"].str.upper() == ticker.upper()].copy()
    return df.copy()
