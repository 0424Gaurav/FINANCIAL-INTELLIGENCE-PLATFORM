from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

FILTER_COLUMNS = {
    "roe_min": "return_on_equity_pct",
    "de_max": "debt_to_equity",
    "fcf_min": "free_cash_flow_cr",
    "revenue_cagr_5yr_min": "revenue_cagr_5yr",
    "pat_cagr_5yr_min": "pat_cagr_5yr",
    "operating_profit_margin_pct_min": "operating_profit_margin_pct",
    "pe_max": "price_earnings",
    "pb_max": "price_to_book",
    "dividend_yield_min": "dividend_yield_pct",
    "interest_coverage_min": "interest_coverage",
    "market_cap_min": "market_cap_cr",
    "net_profit_min": "net_profit",
    "eps_cagr_5yr_min": "eps_cagr_5yr",
    "asset_turnover_min": "asset_turnover",
    "revenue_min": "revenue",
    "dividend_payout_ratio_max": "dividend_payout_ratio_pct",
    "revenue_cagr_3yr_min": "revenue_cagr_3yr",
}

SYNONYMS = {
    "price_earnings": ["price_earnings", "pe", "pe_ratio"],
    "price_to_book": ["price_to_book", "pb", "pb_ratio"],
    "dividend_yield_pct": ["dividend_yield_pct", "dividend_yield"],
    "market_cap_cr": ["market_cap_cr", "market_cap"],
    "net_profit": ["net_profit", "pat"],
    "eps_cagr_5yr": ["eps_cagr_5yr", "eps_cagr"],
    "dividend_payout_ratio_pct": ["dividend_payout_ratio_pct", "dividend_payout_ratio", "dividend_payout"],
    "revenue_cagr_3yr": ["revenue_cagr_3yr", "revenue_cagr_3yr_pct"],
}

COMPOSITE_WEIGHT_MAP = {
    "roe": 0.35,
    "roce": 0.35,
    "npm": 0.10,
    "fcf_cagr": 0.15,
    "cfo_pat": 0.10,
    "fcf_positive": 0.05,
    "revenue_cagr": 0.10,
    "pat_cagr": 0.10,
    "de_score": 0.10,
    "icr_score": 0.05,
}


def load_config(config_path: Path) -> dict[str, Any]:
    text = config_path.read_text(encoding="utf-8")
    return yaml.safe_load(text)


def _resolve_source_column(source_column: str, columns: pd.Index) -> str | None:
    if source_column in columns:
        return source_column
    for candidate in SYNONYMS.get(source_column, []):
        if candidate in columns:
            return candidate
    return None


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def _passes_threshold(value: Any, threshold: Any, condition: str) -> bool:
    if value is None:
        return False
    threshold_value = _to_float(threshold)
    value = _to_float(value)
    if threshold_value is None or value is None:
        return False
    if condition == "min":
        return value >= threshold_value
    if condition == "max":
        return value <= threshold_value
    return False


def _build_cagr_map(series: pd.Series, years: pd.Series, window: int) -> pd.Series:
    output = pd.Series(index=series.index, dtype="float64")
    if len(series) == 0:
        return output
    ordered = pd.DataFrame({"year": years, "value": series, "index": series.index}).sort_values("year")
    values_by_year = dict(zip(ordered["year"], ordered["value"]))
    for _, row in ordered.iterrows():
        year = int(row["year"])
        start_value = values_by_year.get(year - window)
        value = row["value"]
        if start_value is None or value is None or start_value == 0:
            output.at[row["index"]] = None
            continue
        try:
            output.at[row["index"]] = ((value / start_value) ** (1 / window) - 1) * 100
        except (ZeroDivisionError, ValueError):
            output.at[row["index"]] = None
    return output


def apply_filters(df: pd.DataFrame, thresholds: dict[str, Any]) -> pd.DataFrame:
    df = df.copy()
    if "year" in df.columns and "company_id" in df.columns:
        df["latest_year_for_company"] = df.groupby("company_id")["year"].transform("max")
    boolean_mask = pd.Series(True, index=df.index)
    for filter_name, filter_value in thresholds.items():
        if filter_name == "fcf_latest_positive":
            positive_latest = (df["latest_year_for_company"] == df["year"]) & (df["free_cash_flow_cr"] > 0)
            boolean_mask &= positive_latest.fillna(False)
            continue
        if filter_name == "de_declining_yoY":
            de_change = df.sort_values(["company_id", "year"]).groupby("company_id")["debt_to_equity"].diff()
            boolean_mask &= de_change < 0
            continue
        source_col = FILTER_COLUMNS.get(filter_name)
        if source_col is None:
            continue
        resolved = _resolve_source_column(source_col, df.columns)
        if resolved is None:
            continue
        condition = "min" if filter_name.endswith("_min") else "max"
        if resolved == "debt_to_equity" and "broad_sector" in df.columns:
            filter_mask = (df[resolved] <= _to_float(filter_value)) | (df["broad_sector"] == "Financials")
        elif resolved == "interest_coverage" and condition == "min":
            filter_mask = _passes_threshold(df[resolved], filter_value, condition) | (df.get("icr_label") == "Debt Free")
        else:
            filter_mask = _passes_threshold(df[resolved], filter_value, condition)
        boolean_mask &= filter_mask.fillna(False)
    return df[boolean_mask].copy()


def compute_composite_quality_score(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "free_cash_flow_cr" in df.columns and "company_id" in df.columns and "year" in df.columns:
        df["fcf_cagr_5yr"] = df.groupby("company_id")["free_cash_flow_cr"].transform(
            lambda g: _build_cagr_map(g, df.loc[g.index, "year"], 5)
        )
    if "revenue" in df.columns and "company_id" in df.columns and "year" in df.columns:
        df["revenue_cagr_3yr"] = df.groupby("company_id")["revenue"].transform(
            lambda g: _build_cagr_map(g, df.loc[g.index, "year"], 3)
        )

    def normalize(series: pd.Series) -> pd.Series:
        clipped = series.clip(lower=series.quantile(0.10), upper=series.quantile(0.90))
        if clipped.max() == clipped.min():
            return clipped.apply(lambda _: 50.0)
        return 100.0 * (clipped - clipped.min()) / (clipped.max() - clipped.min())

    score_frame = pd.DataFrame(index=df.index)
    score_frame["roce"] = normalize(df["return_on_capital_employed_pct"].fillna(0.0))
    score_frame["roe"] = normalize(df["return_on_equity_pct"].fillna(0.0))
    score_frame["npm"] = normalize(df["net_profit_margin_pct"].fillna(0.0))
    score_frame["fcf_cagr"] = normalize(df["fcf_cagr_5yr"].fillna(0.0))
    score_frame["cfo_pat"] = normalize(df["cash_from_operations_cr"].fillna(0.0))
    score_frame["fcf_positive"] = df["free_cash_flow_cr"].gt(0).astype(float) * 100
    score_frame["revenue_cagr"] = normalize(df["revenue_cagr_5yr"].fillna(0.0))
    score_frame["pat_cagr"] = normalize(df["pat_cagr_5yr"].fillna(0.0))
    score_frame["de_score"] = 100.0 - normalize(
        df["debt_to_equity"].fillna(df["debt_to_equity"].max() if df["debt_to_equity"].notna().any() else 0.0)
    )
    score_frame["icr_score"] = normalize(
        df["interest_coverage"].replace({math.inf: df["interest_coverage"].max() if df["interest_coverage"].notna().any() else 0.0}).fillna(0.0)
    )

    weighted = (
        score_frame["roe"] * COMPOSITE_WEIGHT_MAP["roe"]
        + score_frame["roce"] * COMPOSITE_WEIGHT_MAP["roce"]
        + score_frame["npm"] * COMPOSITE_WEIGHT_MAP["npm"]
        + score_frame["fcf_cagr"] * COMPOSITE_WEIGHT_MAP["fcf_cagr"]
        + score_frame["cfo_pat"] * COMPOSITE_WEIGHT_MAP["cfo_pat"]
        + score_frame["fcf_positive"] * COMPOSITE_WEIGHT_MAP["fcf_positive"]
        + score_frame["revenue_cagr"] * COMPOSITE_WEIGHT_MAP["revenue_cagr"]
        + score_frame["pat_cagr"] * COMPOSITE_WEIGHT_MAP["pat_cagr"]
        + score_frame["de_score"] * COMPOSITE_WEIGHT_MAP["de_score"]
        + score_frame["icr_score"] * COMPOSITE_WEIGHT_MAP["icr_score"]
    )
    df["composite_quality_score"] = weighted.round(2)

    if "broad_sector" in df.columns:
        df["composite_quality_score"] = df.groupby("broad_sector")["composite_quality_score"].transform(
            lambda sub: normalize(sub.fillna(0.0)).round(2) if len(sub) > 1 else pd.Series(50.0, index=sub.index)
        )
    return df


def sort_and_enrich(df: pd.DataFrame) -> pd.DataFrame:
    df_out = df.copy()
    df_out["composite_quality_score"] = df_out["composite_quality_score"].fillna(0.0)
    return df_out.sort_values("composite_quality_score", ascending=False)


def create_preset_dataframes(df: pd.DataFrame, config: dict[str, Any]) -> dict[str, pd.DataFrame]:
    presets = config.get("presets", {})
    outputs: dict[str, pd.DataFrame] = {}
    for preset_name, preset_filters in presets.items():
        filtered = apply_filters(df, preset_filters)
        scored = compute_composite_quality_score(filtered)
        outputs[preset_name] = sort_and_enrich(scored)
    return outputs
