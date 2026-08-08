from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List


class ValidationError(Exception):
    """Raised when validation setup is invalid."""


class DataValidator:
    def __init__(self, output_dir: str | Path | None = None):
        self.output_dir = Path(output_dir or "output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate(self, rows: List[Dict[str, object]]) -> List[Dict[str, object]]:
        failures: List[Dict[str, object]] = []
        for index, row in enumerate(rows, start=1):
            if not row.get("amfi_code"):
                failures.append({"rule": "DQ-01", "severity": "CRITICAL", "message": f"Row {index}: Missing amfi_code"})
            if not row.get("scheme_name"):
                failures.append({"rule": "DQ-02", "severity": "WARNING", "message": f"Row {index}: Missing scheme_name"})
            if row.get("expense_ratio_pct") is not None:
                try:
                    value = float(row.get("expense_ratio_pct", 0))
                except (TypeError, ValueError):
                    continue
                if value < 0:
                    failures.append({"rule": "DQ-03", "severity": "CRITICAL", "message": f"Row {index}: Negative expense_ratio_pct"})
            if row.get("amount_inr") is not None:
                try:
                    value = float(row.get("amount_inr", 0))
                except (TypeError, ValueError):
                    continue
                if value < 0:
                    failures.append({"rule": "DQ-04", "severity": "WARNING", "message": f"Row {index}: Negative amount_inr"})
        return failures

    def write_failures(self, failures: List[Dict[str, object]]) -> Path:
        output_path = self.output_dir / "validation_failures.csv"
        with output_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["rule", "severity", "message"])
            writer.writeheader()
            writer.writerows(failures)
        return output_path


def main() -> None:
    validator = DataValidator(output_dir="output")
    rows = [
        {"amfi_code": 119551, "scheme_name": "SBI Bluechip", "expense_ratio_pct": 1.54, "amount_inr": 1000.0},
        {"amfi_code": None, "scheme_name": "", "expense_ratio_pct": -0.5, "amount_inr": -10.0},
    ]
    failures = validator.validate(rows)
    validator.write_failures(failures)
    print(f"Validation report written to {validator.output_dir / 'validation_failures.csv'}")


if __name__ == "__main__":
    main()
