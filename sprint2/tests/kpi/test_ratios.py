from src.analytics import ratios


def test_net_profit_margin_normal_case():
    assert ratios.net_profit_margin(50, 200) == 25.0


def test_net_profit_margin_zero_sales_returns_none():
    assert ratios.net_profit_margin(100, 0) is None


def test_operating_profit_margin_cross_check_mismatch():
    result = ratios.operating_profit_margin(30, 150, opm_percentage=15)
    assert result["value"] == 20.0
    assert result["mismatch"] is True


def test_return_on_equity_negative_equity_returns_none():
    assert ratios.return_on_equity(30, -100, 10) is None


def test_return_on_assets_zero_assets_returns_none():
    assert ratios.return_on_assets(20, 0) is None


def test_debt_to_equity_debt_free_returns_zero():
    result = ratios.debt_to_equity(0, 100, 50, broad_sector="Industrial")
    assert result["value"] == 0.0
    assert result["high_leverage_flag"] is False


def test_debt_to_equity_high_leverage_flag():
    result = ratios.debt_to_equity(600, 100, 10, broad_sector="Industrial")
    assert result["value"] == 600 / 110
    assert result["high_leverage_flag"] is True


def test_interest_coverage_ratio_debt_free_label():
    result = ratios.interest_coverage_ratio(50, 5, 0)
    assert result["value"] is None
    assert result["label"] == "Debt Free"


def test_interest_coverage_ratio_warning_flag():
    result = ratios.interest_coverage_ratio(10, 0, 10)
    assert result["value"] == 1.0
    assert result["warning_flag"] is True
