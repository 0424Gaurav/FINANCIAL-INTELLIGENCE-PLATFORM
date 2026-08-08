from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

PEER_COLUMNS = [
    "company_id",
    "peer_group_name",
    "metric",
    "value",
    "percentile_rank",
    "year",
]

PEER_METRICS = {
    "ROE": "return_on_equity_pct",
    "ROCE": "return_on_capital_employed_pct",
    "Net Profit Margin": "net_profit_margin_pct",
    "D/E": "debt_to_equity",
    "FCF": "free_cash_flow_cr",
    "PAT CAGR 5yr": "pat_cagr_5yr",
    "Revenue CAGR 5yr": "revenue_cagr_5yr",
    "EPS CAGR 5yr": "eps_cagr_5yr",
    "Interest Coverage": "interest_coverage",
    "Asset Turnover": "asset_turnover",
}


def _percent_rank(series: pd.Series, ascending: bool = False) -> pd.Series:
    valid = series.dropna()
    n = len(valid)
    if n <= 1:
        return pd.Series(1.0, index=series.index)
    ranks = valid.rank(method="min", ascending=ascending)
    percentiles = (ranks - 1) / (n - 1)
    return percentiles.reindex(series.index)


def compute_peer_percentiles(
    financial_ratios: pd.DataFrame, peer_groups: pd.DataFrame, year: int | None = None
) -> pd.DataFrame:
    if year is not None:
        financial_ratios = financial_ratios[financial_ratios["year"] == year]
    merged = financial_ratios.merge(peer_groups, how="left", on="company_id")
    results: list[dict[str, Any]] = []
    for (peer_group, year), group_frame in merged.groupby(["peer_group_name", "year"]):
        if pd.isna(peer_group):
            continue
        for label, column in PEER_METRICS.items():
            if column not in group_frame.columns:
                continue
            values = group_frame[column]
            ascending = label == "D/E"
            pct = _percent_rank(values, ascending=ascending)
            if label == "D/E":
                pct = 1.0 - pct
            for idx, row in group_frame.iterrows():
                results.append(
                    {
                        "company_id": row["company_id"],
                        "peer_group_name": peer_group,
                        "metric": label,
                        "value": row[column],
                        "percentile_rank": float(pct.loc[idx]) if not pd.isna(row[column]) else None,
                        "year": row["year"],
                    }
                )
    return pd.DataFrame(results, columns=PEER_COLUMNS)


def write_peer_percentiles_sqlite(df: pd.DataFrame, db_path: Path) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS peer_percentiles (company_id INTEGER, peer_group_name TEXT, metric TEXT, value REAL, percentile_rank REAL, year INTEGER, PRIMARY KEY(company_id, peer_group_name, metric, year))"
        )
        df.to_sql("peer_percentiles", conn, if_exists="replace", index=False)
