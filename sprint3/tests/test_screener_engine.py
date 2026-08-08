from pathlib import Path

import pandas as pd

from src.screener.engine import apply_filters, compute_composite_quality_score, load_config


def test_apply_filters_skips_financials_de_when_used():
    df = pd.DataFrame([
        {"company_id": 1, "year": 2024, "debt_to_equity": 5.0, "broad_sector": "Financials"},
        {"company_id": 2, "year": 2024, "debt_to_equity": 0.5, "broad_sector": "Industrial"},
    ])
    filtered = apply_filters(df, {"de_max": 1.0})
    assert len(filtered) == 2


def test_interest_coverage_debt_free_passes_any_minimum():
    df = pd.DataFrame([
        {"company_id": 1, "year": 2024, "interest_coverage": None, "icr_label": "Debt Free"},
        {"company_id": 2, "year": 2024, "interest_coverage": 0.5, "icr_label": None},
    ])
    filtered = apply_filters(df, {"interest_coverage_min": 1.0})
    assert len(filtered) == 1
    assert filtered.iloc[0]["company_id"] == 1


def test_compute_composite_quality_score_sector_normalises():
    df = pd.DataFrame([
        {
            "company_id": 1,
            "year": 2024,
            "broad_sector": "Industrial",
            "return_on_equity_pct": 10,
            "return_on_capital_employed_pct": 12,
            "net_profit_margin_pct": 8,
            "free_cash_flow_cr": 50,
            "cash_from_operations_cr": 80,
            "interest_coverage": 3,
            "revenue_cagr_5yr": 10,
            "pat_cagr_5yr": 12,
            "debt_to_equity": 1,
        },
        {
            "company_id": 2,
            "year": 2024,
            "broad_sector": "Industrial",
            "return_on_equity_pct": 20,
            "return_on_capital_employed_pct": 18,
            "net_profit_margin_pct": 15,
            "free_cash_flow_cr": 120,
            "cash_from_operations_cr": 120,
            "interest_coverage": 6,
            "revenue_cagr_5yr": 12,
            "pat_cagr_5yr": 18,
            "debt_to_equity": 0.5,
        },
    ])
    scored = compute_composite_quality_score(df)
    assert "composite_quality_score" in scored.columns
    assert scored.loc[scored["company_id"] == 2, "composite_quality_score"].iloc[0] > scored.loc[scored["company_id"] == 1, "composite_quality_score"].iloc[0]
