from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from src.analytics.engine import (
    build_capital_allocation,
    build_financial_ratios,
    save_capital_allocation,
    save_ratio_edge_cases,
    write_financial_ratios_sqlite,
)


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "sprint2.db"
SCHEMA_PATH = ROOT / "db" / "schema.sql"
OUTPUT_DIR = ROOT / "output"


def load_input_data(input_csv: Path) -> pd.DataFrame:
    return pd.read_csv(input_csv)


def create_schema(db_path: Path, schema_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        conn.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprint2 ratio engine runner")
    parser.add_argument("--input", required=True, help="Path to input company-year CSV data")
    parser.add_argument("--db", default=str(DB_PATH), help="SQLite database path")
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Directory for CSV output")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    df = load_input_data(input_path)
    rows = df.to_dict(orient="records")

    financial_ratios = build_financial_ratios(rows)
    financial_ratios = financial_ratios.fillna(value={
        "icr_label": "",
        "roce_benchmark": None,
        "composite_quality_score": None,
    })
    create_schema(Path(args.db), SCHEMA_PATH)
    write_financial_ratios_sqlite(financial_ratios, Path(args.db))

    capital_allocation = build_capital_allocation(rows)
    save_capital_allocation(capital_allocation, output_dir / "capital_allocation.csv")

    edge_logs = financial_ratios.attrs.get("edge_logs", [])
    save_ratio_edge_cases(edge_logs, output_dir / "ratio_edge_cases.log")

    print(f"Wrote financial_ratios to {args.db}")
    print(f"Wrote capital_allocation.csv and ratio_edge_cases.log to {output_dir}")


if __name__ == "__main__":
    main()
