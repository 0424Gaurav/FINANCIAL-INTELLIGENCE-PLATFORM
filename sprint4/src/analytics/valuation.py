from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "output"


def _resolve_path(filename: str) -> Path:
    return DATA_DIR / filename


def compute_valuation_summary() -> pd.DataFrame:
    valuation = pd.read_excel(_resolve_path("market_cap.xlsx"))
    valuation = valuation.copy()
    valuation["FCF_yield_pct"] = (valuation["FCF"] / valuation["market_cap_crore"]) * 100
    valuation["latest_year"] = 2024
    sector_medians = valuation.groupby("sector")["P/E"].median().rename("sector_median_pe")
    valuation = valuation.merge(sector_medians, on="sector", how="left")
    valuation["PE_vs_sector_median_pct"] = (valuation["P/E"] / valuation["sector_median_pe"]) * 100

    def assign_flag(row: pd.Series) -> str:
        if pd.isna(row["sector_median_pe"]) or pd.isna(row["P/E"]):
            return "Fair"
        if row["P/E"] > row["sector_median_pe"] * 1.5:
            return "Caution"
        if row["P/E"] < row["sector_median_pe"] * 0.7:
            return "Discount"
        return "Fair"

    valuation["flag"] = valuation.apply(assign_flag, axis=1)
    valuation = valuation.rename(columns={"P/E": "P/E", "P/B": "P/B", "EV/EBITDA": "EV/EBITDA"})
    summary = valuation[
        [
            "company_id",
            "company_name",
            "sector",
            "P/E",
            "P/B",
            "EV/EBITDA",
            "FCF_yield_pct",
            "sector_median_pe",
            "PE_vs_sector_median_pct",
            "flag",
        ]
    ].copy()
    summary = summary.rename(columns={"sector_median_pe": "5yr_median_PE"})
    return summary


def export_valuation_outputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    summary = compute_valuation_summary()
    summary_path = OUTPUT_DIR / "valuation_summary.xlsx"
    flags_path = OUTPUT_DIR / "valuation_flags.csv"
    summary.to_excel(summary_path, index=False)
    summary[summary["flag"].isin(["Caution", "Discount"])].to_csv(flags_path, index=False)
    return summary, summary[summary["flag"].isin(["Caution", "Discount"])].copy()


if __name__ == "__main__":
    export_valuation_outputs()
