from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional


class CAGRFlag(str, Enum):
    DECLINE_TO_LOSS = "DECLINE_TO_LOSS"
    TURNAROUND = "TURNAROUND"
    BOTH_NEGATIVE = "BOTH_NEGATIVE"
    ZERO_BASE = "ZERO_BASE"
    INSUFFICIENT = "INSUFFICIENT"


def compute_cagr(start: float | int | None, end: float | int | None, n: int) -> Dict[str, Optional[object]]:
    if start is None or end is None:
        return {"value": None, "flag": CAGRFlag.INSUFFICIENT}
    if n <= 0:
        return {"value": None, "flag": CAGRFlag.INSUFFICIENT}
    if start == 0:
        return {"value": None, "flag": CAGRFlag.ZERO_BASE}
    if start > 0 and end < 0:
        return {"value": None, "flag": CAGRFlag.DECLINE_TO_LOSS}
    if start < 0 and end > 0:
        return {"value": None, "flag": CAGRFlag.TURNAROUND}
    if start < 0 and end < 0:
        return {"value": None, "flag": CAGRFlag.BOTH_NEGATIVE}

    try:
        value = ((float(end) / float(start)) ** (1 / n) - 1) * 100
    except (ValueError, ZeroDivisionError):
        return {"value": None, "flag": CAGRFlag.INSUFFICIENT}

    return {"value": value, "flag": None}


def revenue_cagr(years: List[int], values: List[float | int | None], window: int) -> Dict[str, Optional[object]]:
    if len(values) < window + 1:
        return {"value": None, "flag": CAGRFlag.INSUFFICIENT}
    start = values[-(window + 1)]
    end = values[-1]
    return compute_cagr(start, end, window)


def pat_cagr(years: List[int], values: List[float | int | None], window: int) -> Dict[str, Optional[object]]:
    return revenue_cagr(years, values, window)


def eps_cagr(years: List[int], values: List[float | int | None], window: int) -> Dict[str, Optional[object]]:
    return revenue_cagr(years, values, window)
