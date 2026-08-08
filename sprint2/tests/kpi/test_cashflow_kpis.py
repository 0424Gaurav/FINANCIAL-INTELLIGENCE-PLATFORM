from src.analytics import cashflow_kpis


def test_free_cash_flow_allows_negative():
    assert cashflow_kpis.free_cash_flow(-10, 5) == -5


def test_cfo_quality_score_returns_none_when_pat_zero():
    assert cashflow_kpis.cfo_quality_score([0, 10], [5, 10]) is None


def test_cfo_quality_category_high_quality():
    assert cashflow_kpis.cfo_quality_category(1.1) == "High Quality"


def test_cfo_quality_category_accrual_risk():
    assert cashflow_kpis.cfo_quality_category(0.4) == "Accrual Risk"


def test_capex_intensity_asset_light():
    assert cashflow_kpis.capex_intensity(2, 100) == 2.0
    assert cashflow_kpis.capex_intensity_category(2.0) == "Asset Light"


def test_capex_intensity_capital_intensive():
    assert cashflow_kpis.capex_intensity_category(9.0) == "Capital Intensive"


def test_free_cash_flow_conversion_rate_none_on_zero_operating_profit():
    assert cashflow_kpis.free_cash_flow_conversion_rate(0, 50) is None


def test_capital_allocation_pattern_mixed():
    sign_values = cashflow_kpis.capital_allocation_pattern(10, -5, 5)
    assert sign_values[0:3] == ("+", "-", "+")
    assert sign_values[3] == "Mixed"
