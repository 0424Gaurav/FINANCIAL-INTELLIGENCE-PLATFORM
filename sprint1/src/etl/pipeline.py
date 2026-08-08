from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd

from .normaliser import normalize_transaction_type
from .validator import DataValidator

ROOT = Path(__file__).resolve().parents[2]
WORKSPACE_ROOT = ROOT.parent.parent
DATA_ROOT = WORKSPACE_ROOT / "Day 1" / "data"
RAW_DIR = DATA_ROOT / "raw"
PROCESSED_DIR = DATA_ROOT / "processed"
DB_PATH = ROOT / "nifty100.db"
SCHEMA_PATH = ROOT / "db" / "schema.sql"
OUTPUT_DIR = ROOT / "output"


def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def build_dim_date(dates: Iterable[str | None]) -> pd.DataFrame:
    values = [d for d in dates if d is not None and str(d).strip()]
    if not values:
        return pd.DataFrame(columns=["date", "date_key", "year", "quarter", "month", "day", "day_of_week", "is_weekend", "is_business_day", "month_name", "quarter_name"])

    frame = pd.DataFrame({"date": pd.to_datetime(values, errors="coerce").dropna()})
    if frame.empty:
        return pd.DataFrame(columns=["date", "date_key", "year", "quarter", "month", "day", "day_of_week", "is_weekend", "is_business_day", "month_name", "quarter_name"])

    frame = frame.sort_values("date").drop_duplicates("date")
    frame["date_key"] = frame["date"].dt.strftime("%Y%m%d").astype(int)
    frame["year"] = frame["date"].dt.year
    frame["quarter"] = frame["date"].dt.quarter
    frame["month"] = frame["date"].dt.month
    frame["day"] = frame["date"].dt.day
    frame["day_of_week"] = frame["date"].dt.day_name()
    frame["is_weekend"] = frame["date"].dt.dayofweek.isin([5, 6])
    frame["is_business_day"] = ~frame["is_weekend"]
    frame["month_name"] = frame["date"].dt.month_name()
    frame["quarter_name"] = frame["quarter"].map(lambda q: f"Q{q}")
    return frame[["date", "date_key", "year", "quarter", "month", "day", "day_of_week", "is_weekend", "is_business_day", "month_name", "quarter_name"]]


def prepare_dim_fund(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["amfi_code", "fund_house", "scheme_name", "category", "plan", "launch_date", "benchmark", "expense_ratio_pct", "risk_category"]].copy()
    out = out.rename(columns={"amfi_code": "amfi_code", "fund_house": "fund_house", "scheme_name": "scheme_name", "category": "category", "plan": "plan", "launch_date": "launch_date", "benchmark": "benchmark", "expense_ratio_pct": "expense_ratio_pct", "risk_category": "risk_category"})
    out["scheme_name"] = out["scheme_name"].fillna("")
    out["fund_house"] = out["fund_house"].fillna("")
    out["plan"] = out["plan"].fillna("")
    out["benchmark"] = out["benchmark"].fillna("")
    out["risk_category"] = out["risk_category"].fillna("")
    out["amfi_code"] = pd.to_numeric(out["amfi_code"], errors="coerce").astype("Int64")
    return out


def prepare_fact_nav(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["amfi_code", "date", "nav"]].copy()
    out = out.rename(columns={"amfi_code": "amfi_code", "date": "date", "nav": "nav"})
    out["amfi_code"] = pd.to_numeric(out["amfi_code"], errors="coerce").astype("Int64")
    out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.date
    out = out.dropna(subset=["amfi_code", "date", "nav"])
    return out


def prepare_fact_transactions(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr", "state", "city", "city_tier", "age_group", "gender", "annual_income_lakh", "payment_mode", "kyc_status"]].copy()
    out["transaction_type"] = out["transaction_type"].apply(normalize_transaction_type)
    out["amfi_code"] = pd.to_numeric(out["amfi_code"], errors="coerce").astype("Int64")
    out["amount_inr"] = pd.to_numeric(out["amount_inr"], errors="coerce")
    out["annual_income_lakh"] = pd.to_numeric(out["annual_income_lakh"], errors="coerce")
    out["transaction_date"] = pd.to_datetime(out["transaction_date"], errors="coerce").dt.date
    out = out.dropna(subset=["investor_id", "transaction_date", "amfi_code"])
    return out


def prepare_fact_performance(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["amfi_code", "scheme_name", "fund_house", "category", "plan", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating", "risk_grade", "anomaly_notes", "anomaly_flag"]].copy()
    out["amfi_code"] = pd.to_numeric(out["amfi_code"], errors="coerce").astype("Int64")
    out["return_1yr_pct"] = pd.to_numeric(out["return_1yr_pct"], errors="coerce")
    out["return_3yr_pct"] = pd.to_numeric(out["return_3yr_pct"], errors="coerce")
    out["return_5yr_pct"] = pd.to_numeric(out["return_5yr_pct"], errors="coerce")
    out["benchmark_3yr_pct"] = pd.to_numeric(out["benchmark_3yr_pct"], errors="coerce")
    out["alpha"] = pd.to_numeric(out["alpha"], errors="coerce")
    out["beta"] = pd.to_numeric(out["beta"], errors="coerce")
    out["sharpe_ratio"] = pd.to_numeric(out["sharpe_ratio"], errors="coerce")
    out["sortino_ratio"] = pd.to_numeric(out["sortino_ratio"], errors="coerce")
    out["std_dev_ann_pct"] = pd.to_numeric(out["std_dev_ann_pct"], errors="coerce")
    out["max_drawdown_pct"] = pd.to_numeric(out["max_drawdown_pct"], errors="coerce")
    out["aum_crore"] = pd.to_numeric(out["aum_crore"], errors="coerce")
    out["expense_ratio_pct"] = pd.to_numeric(out["expense_ratio_pct"], errors="coerce")
    out["morningstar_rating"] = pd.to_numeric(out["morningstar_rating"], errors="coerce")
    out["anomaly_flag"] = out["anomaly_flag"].fillna(False).astype(bool)
    out = out.dropna(subset=["amfi_code"])
    return out


def prepare_fact_aum(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["date", "fund_house", "aum_lakh_crore", "aum_crore", "num_schemes"]].copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce").dt.date
    out["aum_lakh_crore"] = pd.to_numeric(out["aum_lakh_crore"], errors="coerce")
    out["aum_crore"] = pd.to_numeric(out["aum_crore"], errors="coerce")
    out["num_schemes"] = pd.to_numeric(out["num_schemes"], errors="coerce")
    out = out.dropna(subset=["date", "fund_house"])
    return out


def write_to_sqlite(df: pd.DataFrame, table_name: str, conn: sqlite3.Connection) -> None:
    df.to_sql(table_name, conn, if_exists="replace", index=False)


def write_audit(counts: dict[str, int], rejections: dict[str, int]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "load_audit.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["table", "rows_loaded", "rejections"])
        writer.writeheader()
        for name in sorted(counts):
            writer.writerow({"table": name, "rows_loaded": counts[name], "rejections": rejections.get(name, 0)})


def build_database() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    with open(SCHEMA_PATH, "r", encoding="utf-8") as handle:
        conn.executescript(handle.read())

    fund_master = load_csv(PROCESSED_DIR / "01_fund_master.csv")
    nav_history = load_csv(PROCESSED_DIR / "02_nav_history.csv")
    aum_history = load_csv(PROCESSED_DIR / "03_aum_by_fund_house.csv")
    performance = load_csv(PROCESSED_DIR / "07_scheme_performance.csv")
    transactions = load_csv(PROCESSED_DIR / "08_investor_transactions.csv")

    dim_date = build_dim_date(pd.concat([nav_history["date"], aum_history["date"], transactions["transaction_date"]], ignore_index=True))
    dim_fund = prepare_dim_fund(fund_master)
    fact_nav = prepare_fact_nav(nav_history)
    fact_aum = prepare_fact_aum(aum_history)
    fact_performance = prepare_fact_performance(performance)
    fact_transactions = prepare_fact_transactions(transactions)

    write_to_sqlite(dim_date, "dim_date", conn)
    write_to_sqlite(dim_fund, "dim_fund", conn)
    write_to_sqlite(fact_nav, "fact_nav", conn)
    write_to_sqlite(fact_aum, "fact_aum", conn)
    write_to_sqlite(fact_performance, "fact_performance", conn)
    write_to_sqlite(fact_transactions, "fact_transactions", conn)

    counts = {
        "dim_date": len(dim_date),
        "dim_fund": len(dim_fund),
        "fact_nav": len(fact_nav),
        "fact_aum": len(fact_aum),
        "fact_performance": len(fact_performance),
        "fact_transactions": len(fact_transactions),
    }
    write_audit(counts, {})

    validator = DataValidator(output_dir=OUTPUT_DIR)
    validation_rows = dim_fund[["amfi_code", "scheme_name", "expense_ratio_pct"]].to_dict(orient="records")
    validator.write_failures(validator.validate(validation_rows))

    conn.commit()
    conn.close()


def main() -> None:
    build_database()
    print(f"Loaded data into {DB_PATH}")


if __name__ == "__main__":
    main()
