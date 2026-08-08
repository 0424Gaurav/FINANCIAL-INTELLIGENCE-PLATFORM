from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd

from .cashflow_kpis import (
    capex_intensity,
    capex_intensity_category,
    capital_allocation_pattern,
    cfo_quality_category,
    cfo_quality_score,
    free_cash_flow,
    free_cash_flow_conversion_rate,
)
from .cagr import compute_cagr
from .ratios import (
    asset_turnover,
    debt_to_equity,
    interest_coverage_ratio,
    net_profit_margin,
    operating_profit_margin,
    net_debt,
    return_on_assets,
    return_on_capital_employed,
    return_on_equity,
)


KPI_COLUMNS = [
    "company_id",
    "year",
    "net_profit_margin_pct",
    "operating_profit_margin_pct",
    "operating_profit_margin_mismatch",
    "return_on_equity_pct",
    "return_on_capital_employed_pct",
    "roce_benchmark",
    "return_on_assets_pct",
    "debt_to_equity",
    "high_leverage_flag",
    "interest_coverage",
    "icr_label",
    "icr_warning_flag",
    "net_debt",
    "asset_turnover",
    "free_cash_flow_cr",
    "capex_cr",
    "capex_category",
    "earnings_per_share",
    "book_value_per_share",
    "dividend_payout_ratio_pct",
    "total_debt_cr",
    "cash_from_operations_cr",
    "revenue_cagr_5yr",
    "pat_cagr_5yr",
    "eps_cagr_5yr",
    "composite_quality_score",
]


def safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def build_financial_ratios(
    rows: Iterable[Dict[str, Any]],
    sector_benchmarks: Optional[Dict[str, float]] = None,
) -> pd.DataFrame:
    records: List[Dict[str, Any]] = []
    edge_logs: List[str] = []
    rows_list = list(rows)
    raw = pd.DataFrame(rows_list)

    for row in rows_list:
        company_id = row.get("company_id")
        year = row.get("year")
        net_profit = safe_float(row.get("net_profit"))
        sales = safe_float(row.get("sales"))
        operating_profit = safe_float(row.get("operating_profit"))
        opm_percentage = safe_float(row.get("opm_percentage"))
        equity_capital = safe_float(row.get("equity_capital"))
        reserves = safe_float(row.get("reserves"))
        borrowings = safe_float(row.get("borrowings"))
        total_assets = safe_float(row.get("total_assets"))
        other_income = safe_float(row.get("other_income"))
        interest = safe_float(row.get("interest"))
        investments = safe_float(row.get("investments"))
        operating_activity = safe_float(row.get("operating_activity"))
        investing_activity = safe_float(row.get("investing_activity"))
        cfo = safe_float(row.get("cash_from_operations"))
        cfi = safe_float(row.get("cash_from_investing"))
        cff = safe_float(row.get("cash_from_financing"))
        revenue = safe_float(row.get("revenue"))
        pat = safe_float(row.get("pat"))
        eps = safe_float(row.get("eps"))
        book_value_per_share = safe_float(row.get("book_value_per_share"))
        dividend_payout_ratio_pct = safe_float(row.get("dividend_payout_ratio_pct"))
        total_debt_cr = safe_float(row.get("total_debt"))
        cash_from_operations_cr = safe_float(row.get("cash_from_operations"))
        broad_sector = row.get("broad_sector")

        net_profit_margin_pct = net_profit_margin(net_profit, sales)
        opm = operating_profit_margin(operating_profit, sales, opm_percentage)
        roe = return_on_equity(net_profit, equity_capital, reserves)
        roce = return_on_capital_employed(
            safe_float(row.get("ebit")),
            equity_capital,
            reserves,
            borrowings,
            broad_sector=broad_sector,
            sector_benchmarks=sector_benchmarks,
        )
        roa = return_on_assets(net_profit, total_assets)
        de = debt_to_equity(borrowings, equity_capital, reserves, broad_sector=broad_sector)
        icr = interest_coverage_ratio(operating_profit, other_income, interest)
        net_debt_value = net_debt(borrowings, investments)
        asset_turnover_value = asset_turnover(sales, total_assets)
        fcf = free_cash_flow(operating_activity, investing_activity)
        capex_cr = free_cash_flow_conversion_rate(operating_profit, fcf)
        capex_intensity_pct = capex_intensity(investing_activity, sales)

        record: Dict[str, Any] = {
            "company_id": company_id,
            "year": year,
            "net_profit_margin_pct": net_profit_margin_pct,
            "operating_profit_margin_pct": opm["value"],
            "operating_profit_margin_mismatch": opm["mismatch"],
            "return_on_equity_pct": roe,
            "return_on_capital_employed_pct": roce["value"],
            "roce_benchmark": roce["benchmark"],
            "return_on_assets_pct": roa,
            "debt_to_equity": de["value"],
            "high_leverage_flag": de["high_leverage_flag"],
            "interest_coverage": icr["value"],
            "icr_label": icr["label"],
            "icr_warning_flag": icr["warning_flag"],
            "net_debt": net_debt_value,
            "asset_turnover": asset_turnover_value,
            "free_cash_flow_cr": capex_cr,
            "capex_cr": capex_intensity_pct,
            "capex_category": capex_intensity_category(capex_intensity_pct),
            "earnings_per_share": eps,
            "book_value_per_share": book_value_per_share,
            "dividend_payout_ratio_pct": dividend_payout_ratio_pct,
            "total_debt_cr": total_debt_cr,
            "cash_from_operations_cr": cash_from_operations_cr,
            "revenue_cagr_5yr": None,
            "pat_cagr_5yr": None,
            "eps_cagr_5yr": None,
            "composite_quality_score": None,
        }

        if broad_sector == "Financials":
            roce_source = safe_float(row.get("roce_percentage"))
            if roce_source is not None and record["return_on_capital_employed_pct"] is not None:
                diff = abs(record["return_on_capital_employed_pct"] - roce_source)
                if diff > 5.0:
                    edge_logs.append(
                        f"{company_id},{year},ROCE,{record['return_on_capital_employed_pct']:.2f},{roce_source:.2f},{diff:.2f},formula_discrepancy"
                    )
            roe_source = safe_float(row.get("roe_percentage"))
            if roe_source is not None and record["return_on_equity_pct"] is not None:
                diff = abs(record["return_on_equity_pct"] - roe_source)
                if diff > 5.0:
                    edge_logs.append(
                        f"{company_id},{year},ROE,{record['return_on_equity_pct']:.2f},{roe_source:.2f},{diff:.2f},formula_discrepancy"
                    )

        records.append(record)

    df = pd.DataFrame(records, columns=KPI_COLUMNS)
    df.index.name = None

    cagr_maps = _build_cagr_maps(raw, "revenue", 5)
    pat_cagr_maps = _build_cagr_maps(raw, "pat", 5)
    eps_cagr_maps = _build_cagr_maps(raw, "eps", 5)
    quality_maps = _build_cfo_quality_maps(raw)

    if not df.empty:
        df["revenue_cagr_5yr"] = [cagr_maps.get((row.company_id, row.year)) for row in df.itertuples()]
        df["pat_cagr_5yr"] = [pat_cagr_maps.get((row.company_id, row.year)) for row in df.itertuples()]
        df["eps_cagr_5yr"] = [eps_cagr_maps.get((row.company_id, row.year)) for row in df.itertuples()]
        df["composite_quality_score"] = [quality_maps.get((row.company_id, row.year)) for row in df.itertuples()]

    df.attrs["edge_logs"] = edge_logs
    return df


def _build_cagr_maps(raw: pd.DataFrame, value_column: str, window: int) -> dict[tuple[Any, Any], Optional[float]]:
    cagr_by_key: dict[tuple[Any, Any], Optional[float]] = {}
    if value_column not in raw.columns:
        return cagr_by_key
    for company_id, group in raw.groupby("company_id"):
        group = group.sort_values("year")
        values_by_year = {int(year): value for year, value in zip(group["year"], group[value_column]) if pd.notna(year)}
        for year in values_by_year:
            start_year = int(year) - window
            start_value = values_by_year.get(start_year)
            end_value = values_by_year.get(int(year))
            if start_value is None or end_value is None:
                cagr_by_key[(company_id, year)] = None
            else:
                cagr_by_key[(company_id, year)] = compute_cagr(start_value, end_value, window)["value"]
    return cagr_by_key


def _build_cfo_quality_maps(raw: pd.DataFrame) -> dict[tuple[Any, Any], Optional[float]]:
    quality_by_key: dict[tuple[Any, Any], Optional[float]] = {}
    for company_id, group in raw.groupby("company_id"):
        group = group.sort_values("year")
        for _, row in group.iterrows():
            year = row["year"]
            if pd.isna(year):
                continue
            window_rows = group[group["year"] <= year].tail(5)
            ratios: list[float] = []
            invalid = False
            for _, window_row in window_rows.iterrows():
                pat = window_row.get("pat")
                cfo = window_row.get("cash_from_operations")
                if pd.isna(pat) or pd.isna(cfo):
                    continue
                if pat == 0:
                    invalid = True
                    break
                ratios.append(float(cfo) / float(pat))
            quality_by_key[(company_id, year)] = None if invalid or not ratios else sum(ratios) / len(ratios)
    return quality_by_key


def build_capital_allocation(rows: Iterable[Dict[str, Any]]) -> pd.DataFrame:
    records: List[Dict[str, Any]] = []
    for row in rows:
        company_id = row.get("company_id")
        year = row.get("year")
        cfo = safe_float(row.get("cash_from_operations"))
        cfi = safe_float(row.get("cash_from_investing"))
        cff = safe_float(row.get("cash_from_financing"))
        if cfo is None or cfi is None or cff is None:
            continue
        pat = safe_float(row.get("pat"))
        cfo_pat_ratio = None if pat is None or pat == 0 else cfo / pat
        cfo_sign, cfi_sign, cff_sign, label = capital_allocation_pattern(cfo, cfi, cff, cfo_pat_ratio=cfo_pat_ratio)
        records.append(
            {
                "company_id": company_id,
                "year": year,
                "cfo_sign": cfo_sign,
                "cfi_sign": cfi_sign,
                "cff_sign": cff_sign,
                "pattern_label": label,
            }
        )
    return pd.DataFrame(records)


def write_financial_ratios_sqlite(df: pd.DataFrame, db_path: Path, table_name: str = "financial_ratios") -> None:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)


def save_capital_allocation(df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def save_ratio_edge_cases(edge_logs: Iterable[str], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        handle.write("company_id,year,metric,computed,source,difference,category\n")
        for line in edge_logs:
            handle.write(f"{line}\n")
