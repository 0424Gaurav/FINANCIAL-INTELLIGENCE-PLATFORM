import pandas as pd

from src.etl.pipeline import build_dim_date
from src.etl.validator import DataValidator


def test_build_dim_date_creates_expected_columns():
    df = build_dim_date(["2024-01-01", "2024-01-02", None])
    assert list(df.columns) == ["date", "date_key", "year", "quarter", "month", "day", "day_of_week", "is_weekend", "is_business_day", "month_name", "quarter_name"]
    assert df.iloc[0]["year"] == 2024
    assert df.iloc[0]["month"] == 1


def test_validator_reports_missing_required_field():
    validator = DataValidator(output_dir="output")
    failures = validator.validate([{"amfi_code": None, "scheme_name": ""}, {"amfi_code": 123456, "scheme_name": "Example"}])
    assert any(failure["rule"] == "DQ-01" for failure in failures)
