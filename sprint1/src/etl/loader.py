from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Iterable, List, Dict, Any

from .normaliser import normalize_ticker, normalize_year


class ETLLoader:
    def __init__(self, db_path: str | Path = "nifty100.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def create_empty_audit(self) -> Path:
        return self.build_audit({"companies": 0, "profitandloss": 0}, {})

    def create_schema(self, schema_sql: str | Path) -> None:
        schema_sql = Path(schema_sql)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.executescript(schema_sql.read_text(encoding="utf-8"))
            conn.commit()

    def load_rows(self, table_name: str, rows: Iterable[Dict[str, Any]]) -> int:
        rows = list(rows)
        if not rows:
            return 0
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            columns = list(rows[0].keys())
            placeholders = ", ".join(["?" for _ in columns])
            column_sql = ", ".join(columns)
            conn.executemany(
                f"INSERT INTO {table_name} ({column_sql}) VALUES ({placeholders})",
                [tuple(row.get(col) for col in columns) for row in rows],
            )
            conn.commit()
        return len(rows)

    def build_audit(self, counts: Dict[str, int], rejections: Dict[str, int]) -> Path:
        output_dir = self.db_path.parent / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "load_audit.csv"
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["table", "rows_loaded", "rejections"])
            writer.writeheader()
            for table_name in sorted(counts):
                writer.writerow({
                    "table": table_name,
                    "rows_loaded": counts[table_name],
                    "rejections": rejections.get(table_name, 0),
                })
        return path


def main() -> None:
    loader = ETLLoader(db_path=Path("nifty100.db"))
    loader.create_schema(Path("db/schema.sql"))
    loader.create_empty_audit()
    print("Schema created and load audit written.")


if __name__ == "__main__":
    main()
