from __future__ import annotations

import re
from typing import Optional


def normalize_year(value: object) -> Optional[int]:
    """Normalize a wide range of year-like values to a 4-digit year."""
    if value is None:
        return None

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if abs(int(value)) > 9999:
            return None
        return int(value)

    if isinstance(value, str):
        text = value.strip().lower()
        if not text:
            return None

        match = re.search(r"(19|20)\d{2}", text)
        if match:
            return int(match.group(0))

        match = re.search(r"fy\s*(\d{2,4})", text)
        if match:
            year = int(match.group(1))
            if year < 100:
                year += 2000 if year < 70 else 1900
            return year

        match = re.search(r"\b(\d{2})\b", text)
        if match and 0 <= int(match.group(1)) <= 99:
            return 2000 + int(match.group(1))

        return None

    return None


def normalize_ticker(value: object) -> Optional[str]:
    """Normalize common company names and tickers to a canonical ticker style."""
    if value is None:
        return None

    if isinstance(value, str):
        text = value.strip().upper()
        if not text:
            return None

        text = text.replace(" LTD", "").replace(" LIMITED", "")
        text = re.sub(r"[^A-Z0-9]+", "", text)

        aliases = {
            "RELIANCEINDUSTRIES": "RELIANCE",
            "RELIANCE": "RELIANCE",
            "RIL": "RIL",
            "TCS": "TCS",
            "HDFCBANK": "HDFCBANK",
            "HDFCLIFE": "HDFCLIFE",
            "ICICIBANK": "ICICIBANK",
            "AXISBANK": "AXISBANK",
            "SBI": "SBI",
            "SBILIFE": "SBILIFE",
            "INFY": "INFY",
        }
        return aliases.get(text, text)

    return None


def normalize_transaction_type(value: object) -> Optional[str]:
    """Normalize common transaction-type labels to the canonical values used in the schema."""
    if value is None:
        return None

    if isinstance(value, str):
        text = value.strip().lower()
        if not text:
            return None
        if text in {"sip", "sips"}:
            return "SIP"
        if text in {"lumpsum", "lump sum", "one-time", "one time"}:
            return "Lumpsum"
        if text in {"redemption", "redeem", "redeemable"}:
            return "Redemption"
        return value.strip()

    return None
