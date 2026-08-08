import pandas as pd

from src.analytics.peer import compute_peer_percentiles


def test_peer_percentiles_inverts_de_ranking():
    financial_ratios = pd.DataFrame([
        {"company_id": 1, "year": 2024, "debt_to_equity": 0.5, "return_on_equity_pct": 20, "return_on_capital_employed_pct": 15, "net_profit_margin_pct": 10, "free_cash_flow_cr": 10, "pat_cagr_5yr": 15, "revenue_cagr_5yr": 12, "eps_cagr_5yr": 10, "interest_coverage": 5, "asset_turnover": 1.0},
        {"company_id": 2, "year": 2024, "debt_to_equity": 2.0, "return_on_equity_pct": 15, "return_on_capital_employed_pct": 12, "net_profit_margin_pct": 8, "free_cash_flow_cr": 8, "pat_cagr_5yr": 10, "revenue_cagr_5yr": 8, "eps_cagr_5yr": 8, "interest_coverage": 3, "asset_turnover": 0.8},
    ])
    peer_groups = pd.DataFrame([
        {"company_id": 1, "peer_group_name": "Test Group"},
        {"company_id": 2, "peer_group_name": "Test Group"},
    ])
    result = compute_peer_percentiles(financial_ratios, peer_groups)
    de_rank_1 = result[(result["company_id"] == 1) & (result["metric"] == "D/E")]["percentile_rank"].iloc[0]
    de_rank_2 = result[(result["company_id"] == 2) & (result["metric"] == "D/E")]["percentile_rank"].iloc[0]
    assert de_rank_1 > de_rank_2
