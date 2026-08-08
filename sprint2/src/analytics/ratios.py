from __future__ import annotations

from typing import Any, Dict, Optional


def net_profit_margin(net_profit: float | int | None, sales: float | int | None) -> Optional[float]:
    if net_profit is None or sales is None:
        return None
    if sales == 0:
        return None
    return (net_profit / sales) * 100


def operating_profit_margin(
    operating_profit: float | int | None,
    sales: float | int | None,
    opm_percentage: float | int | None = None,
    tolerance_pct: float = 1.0,
) -> Dict[str, Optional[float | bool]]:
    if operating_profit is None or sales is None:
        return {"value": None, "mismatch": False}
    if sales == 0:
        return {"value": None, "mismatch": False}
    computed = (operating_profit / sales) * 100
    mismatch = False
    if opm_percentage is not None:
        try:
            mismatch = abs(computed - float(opm_percentage)) > tolerance_pct
        except (TypeError, ValueError):
            mismatch = False
    return {"value": computed, "mismatch": mismatch}


def return_on_equity(
    net_profit: float | int | None,
    equity_capital: float | int | None,
    reserves: float | int | None,
) -> Optional[float]:
    if net_profit is None or equity_capital is None or reserves is None:
        return None
    denominator = equity_capital + reserves
    if denominator <= 0:
        return None
    return (net_profit / denominator) * 100


def return_on_capital_employed(
    ebit: float | int | None,
    equity_capital: float | int | None,
    reserves: float | int | None,
    borrowings: float | int | None,
    broad_sector: str | None = None,
    sector_benchmarks: Dict[str, float] | None = None,
) -> Dict[str, Optional[float | str]]:
    if ebit is None or equity_capital is None or reserves is None or borrowings is None:
        return {"value": None, "benchmark": None}
    denominator = equity_capital + reserves + borrowings
    if denominator == 0:
        return {"value": None, "benchmark": None}
    value = (ebit / denominator) * 100
    benchmark = None
    if broad_sector == "Financials" and sector_benchmarks is not None:
        benchmark = sector_benchmarks.get("ROCE", None)
    return {"value": value, "benchmark": benchmark}


def return_on_assets(net_profit: float | int | None, total_assets: float | int | None) -> Optional[float]:
    if net_profit is None or total_assets is None:
        return None
    if total_assets == 0:
        return None
    return (net_profit / total_assets) * 100


def debt_to_equity(
    borrowings: float | int | None,
    equity_capital: float | int | None,
    reserves: float | int | None,
    broad_sector: str | None = None,
) -> Dict[str, Optional[float | bool]]:
    if borrowings is None or equity_capital is None or reserves is None:
        return {"value": None, "high_leverage_flag": False}
    denominator = equity_capital + reserves
    if borrowings == 0:
        return {"value": 0.0, "high_leverage_flag": False}
    if denominator == 0:
        return {"value": None, "high_leverage_flag": False}
    ratio = borrowings / denominator
    high_leverage_flag = False
    if broad_sector != "Financials" and ratio > 5:
        high_leverage_flag = True
    return {"value": ratio, "high_leverage_flag": high_leverage_flag}


def interest_coverage_ratio(
    operating_profit: float | int | None,
    other_income: float | int | None,
    interest: float | int | None,
) -> Dict[str, Optional[float | str | bool]]:
    if operating_profit is None or other_income is None or interest is None:
        return {"value": None, "label": None, "warning_flag": False}
    if interest == 0:
        return {"value": None, "label": "Debt Free", "warning_flag": False}
    value = (operating_profit + other_income) / interest
    warning_flag = value < 1.5
    return {"value": value, "label": None, "warning_flag": warning_flag}


def net_debt(borrowings: float | int | None, investments: float | int | None) -> Optional[float]:
    if borrowings is None or investments is None:
        return None
    return borrowings - investments


def asset_turnover(sales: float | int | None, total_assets: float | int | None) -> Optional[float]:
    if sales is None or total_assets is None:
        return None
    if total_assets == 0:
        return None
    return sales / total_assets
