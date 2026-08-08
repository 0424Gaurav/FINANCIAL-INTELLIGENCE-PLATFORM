from __future__ import annotations

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "sprint2.db"
OUTPUT_DIR = ROOT / "output"

print("Checking generated Sprint2 outputs...")
print("output files:", sorted([p.name for p in OUTPUT_DIR.iterdir() if p.is_file()]))

with sqlite3.connect(DB_PATH) as conn:
    cur = conn.cursor()
    tables = [row[0] for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print("tables:", tables)
    if "financial_ratios" in tables:
        count = cur.execute("SELECT COUNT(*) FROM financial_ratios").fetchone()[0]
        print("financial_ratios count:", count)
        print("sample rows:")
        for row in cur.execute("SELECT company_id, year, net_profit_margin_pct, operating_profit_margin_pct, return_on_equity_pct FROM financial_ratios LIMIT 3"):
            print(row)

print("\nPreview capital_allocation.csv:")
with open(OUTPUT_DIR / "capital_allocation.csv", "r", encoding="utf-8") as handle:
    for i, line in enumerate(handle):
        print(line.strip())
        if i >= 4:
            break

print("\nPreview ratio_edge_cases.log:")
with open(OUTPUT_DIR / "ratio_edge_cases.log", "r", encoding="utf-8") as handle:
    for i, line in enumerate(handle):
        print(line.strip())
        if i >= 4:
            break
