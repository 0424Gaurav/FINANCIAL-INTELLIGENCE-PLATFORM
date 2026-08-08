from src.etl.validator import DataValidator


def test_validator_writes_csv(tmp_path):
    validator = DataValidator(output_dir=tmp_path)
    failures = validator.validate([
        {"amfi_code": 119551, "scheme_name": "Test", "expense_ratio_pct": 1.5, "amount_inr": 1000},
        {"amfi_code": None, "scheme_name": "", "expense_ratio_pct": -1.0, "amount_inr": -10},
    ])
    output_path = validator.write_failures(failures)
    assert output_path.exists()
    assert any(failure["rule"] == "DQ-01" for failure in failures)
    assert any(failure["rule"] == "DQ-03" for failure in failures)
