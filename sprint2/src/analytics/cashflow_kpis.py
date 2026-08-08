from __future__ import annotations

from typing import Optional, Tuple


def free_cash_flow(operating_activity: float | int | None, investing_activity: float | int | None) -> Optional[float]:
    if operating_activity is None or investing_activity is None:
        return None
    return operating_activity + investing_activity


def cfo_quality_score(pat_values: list[float | int | None], cfo_values: list[float | int | None]) -> Optional[float]:
    if len(pat_values) != len(cfo_values) or len(pat_values) == 0:
        return None
    ratios = []
    for pat, cfo in zip(pat_values, cfo_values):
        if pat is None or cfo is None:
            continue
        if pat == 0:
            return None
        ratios.append(cfo / pat)
    if not ratios:
        return None
    return sum(ratios) / len(ratios)


def cfo_quality_category(score: float | int | None) -> Optional[str]:
    if score is None:
        return None
    if score > 1.0:
        return "High Quality"
    if score >= 0.5:
        return "Moderate"
    return "Accrual Risk"


def capex_intensity(investing_activity: float | int | None, sales: float | int | None) -> Optional[float]:
    if investing_activity is None or sales is None:
        return None
    if sales == 0:
        return None
    return (abs(investing_activity) / sales) * 100


def capex_intensity_category(intensity_pct: float | int | None) -> Optional[str]:
    if intensity_pct is None:
        return None
    if intensity_pct < 3.0:
        return "Asset Light"
    if intensity_pct <= 8.0:
        return "Moderate"
    return "Capital Intensive"


def free_cash_flow_conversion_rate(operating_profit: float | int | None, free_cash_flow_value: float | int | None) -> Optional[float]:
    if operating_profit is None or free_cash_flow_value is None:
        return None
    if operating_profit == 0:
        return None
    return (float(free_cash_flow_value) / float(operating_profit)) * 100


def capital_allocation_pattern(
    cfo: float | int | None,
    cfi: float | int | None,
    cff: float | int | None,
    cfo_pat_ratio: float | int | None = None,
) -> Tuple[str, str, str, str]:
    if cfo is None or cfi is None or cff is None:
        return ("NA", "NA", "NA", "Unknown")
    signs = ["+" if val >= 0 else "-" for val in (cfo, cfi, cff)]
    pattern = tuple(signs)
    label = "Unknown"
    if pattern == ("+", "-", "-"):
        label = "Reinvestor"
        if cfo_pat_ratio is not None and cfo_pat_ratio > 1.0:
            label = "Shareholder Returns"
    elif pattern == ("+", "+", "-"):
        label = "Liquidating Assets"
    elif pattern == ("-", "+", "+"):
        label = "Distress Signal"
    elif pattern == ("-", "-", "+"):
        label = "Growth Funded by Debt"
    elif pattern == ("+", "+", "+"):
        label = "Cash Accumulator"
    elif pattern == ("-", "-", "-"):
        label = "Pre-Revenue"
    elif pattern == ("+", "-", "+"):
        label = "Mixed"
    return (signs[0], signs[1], signs[2], label)
