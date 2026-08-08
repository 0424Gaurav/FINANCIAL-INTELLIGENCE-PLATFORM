import pytest

from src.etl.normaliser import normalize_ticker, normalize_transaction_type, normalize_year


@pytest.mark.parametrize(
    "value, expected",
    [
        (2023, 2023),
        ("2023", 2023),
        ("2022-03", 2022),
        ("FY2023", 2023),
        ("FY 2023", 2023),
        (" 2023 ", 2023),
        ("20/03/2023", 2023),
        ("03/2023", 2023),
        ("2023/24", 2023),
        ("Mar-2023", 2023),
        ("march 2023", 2023),
        ("2023-03-01", 2023),
        ("2023-03", 2023),
        ("FY23", 2023),
        ("2023Q1", 2023),
        ("q4 2023", 2023),
        ("2023-04-15T10:00:00", 2023),
        ("  ", None),
        (None, None),
    ],
)
def test_normalize_year(value, expected):
    assert normalize_year(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("RELIANCE", "RELIANCE"),
        ("reliance", "RELIANCE"),
        (" Reliance ", "RELIANCE"),
        ("reliance industries", "RELIANCE"),
        ("reliance industries ltd", "RELIANCE"),
        ("RIL", "RIL"),
        ("ril", "RIL"),
        ("TCS", "TCS"),
        ("tcs ltd", "TCS"),
        ("hdfc bank", "HDFCBANK"),
        ("icici bank", "ICICIBANK"),
        ("hdfc life", "HDFCLIFE"),
        ("axis bank ltd", "AXISBANK"),
        ("sbi", "SBI"),
        ("sbi life", "SBILIFE"),
        ("", None),
        (None, None),
    ],
)
def test_normalize_ticker(value, expected):
    assert normalize_ticker(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        ("SIP", "SIP"),
        ("sIP", "SIP"),
        ("Lumpsum", "Lumpsum"),
        ("lumpsum", "Lumpsum"),
        ("Redemption", "Redemption"),
        ("redemption", "Redemption"),
        (None, None),
    ],
)
def test_normalize_transaction_type(value, expected):
    assert normalize_transaction_type(value) == expected
