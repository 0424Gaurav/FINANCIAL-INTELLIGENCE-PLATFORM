from src.analytics import cagr


def test_compute_cagr_normal_case():
    result = cagr.compute_cagr(100, 150, 5)
    assert round(result["value"], 4) == round(((150 / 100) ** (1 / 5) - 1) * 100, 4)
    assert result["flag"] is None


def test_compute_cagr_turnaround_flag():
    result = cagr.compute_cagr(-50, 100, 5)
    assert result["value"] is None
    assert result["flag"] == cagr.CAGRFlag.TURNAROUND


def test_compute_cagr_decline_to_loss_flag():
    result = cagr.compute_cagr(50, -20, 5)
    assert result["value"] is None
    assert result["flag"] == cagr.CAGRFlag.DECLINE_TO_LOSS


def test_compute_cagr_both_negative_flag():
    result = cagr.compute_cagr(-100, -50, 5)
    assert result["value"] is None
    assert result["flag"] == cagr.CAGRFlag.BOTH_NEGATIVE


def test_compute_cagr_zero_base_flag():
    result = cagr.compute_cagr(0, 100, 5)
    assert result["value"] is None
    assert result["flag"] == cagr.CAGRFlag.ZERO_BASE


def test_revenue_cagr_insufficient_data():
    result = cagr.revenue_cagr([2019, 2020], [100, 120], 5)
    assert result["value"] is None
    assert result["flag"] == cagr.CAGRFlag.INSUFFICIENT
