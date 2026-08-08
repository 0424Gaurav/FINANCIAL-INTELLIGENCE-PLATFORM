from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

from src.screener.engine import FILTER_COLUMNS, create_preset_dataframes, load_config
from src.analytics.peer import PEER_METRICS, compute_peer_percentiles, write_peer_percentiles_sqlite

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config" / "screener_config.yaml"
DB_PATH = ROOT / "sprint3.db"
OUTPUT_DIR = ROOT / "output"
REPORTS_DIR = ROOT / "reports"
RADAR_DIR = ROOT / "reports" / "radar_charts"

GREEN_FILL = PatternFill(fill_type="solid", fgColor="C6EFCE")
RED_FILL = PatternFill(fill_type="solid", fgColor="FFC7CE")
YELLOW_FILL = PatternFill(fill_type="solid", fgColor="FFEB9C")
BENCHMARK_FILL = PatternFill(fill_type="solid", fgColor="FFD966")


def load_company_data(input_csv: Path) -> pd.DataFrame:
    return pd.read_csv(input_csv)


def load_peer_groups(peer_groups_xlsx: Path) -> pd.DataFrame:
    return pd.read_excel(peer_groups_xlsx)


def _resolve_style_column(name: str, columns: pd.Index) -> str | None:
    if name in columns:
        return name
    for aliases in FILTER_COLUMNS.values():
        if aliases == name and aliases in columns:
            return aliases
    return None


def _apply_threshold_style(worksheet: Any, frame: pd.DataFrame, preset_filters: dict[str, Any]) -> None:
    header = [cell.value for cell in next(worksheet.iter_rows(min_row=1, max_row=1))]
    column_index = {name: idx + 1 for idx, name in enumerate(header) if name is not None}
    for filter_name, threshold in preset_filters.items():
        source_col = FILTER_COLUMNS.get(filter_name)
        if source_col is None or source_col not in frame.columns:
            continue
        if source_col not in column_index:
            continue
        col = column_index[source_col]
        is_min = filter_name.endswith("_min")
        for row_idx, value in enumerate(frame[source_col], start=2):
            cell = worksheet.cell(row=row_idx, column=col)
            if value is None:
                continue
            passes = (value >= threshold) if is_min else (value <= threshold)
            if filter_name == "de_max" and frame.loc[row_idx - 2, "broad_sector"] == "Financials":
                passes = True
            if filter_name == "interest_coverage_min" and frame.loc[row_idx - 2, "icr_label"] == "Debt Free":
                passes = True
            cell.fill = GREEN_FILL if passes else RED_FILL


def write_screener_output(frames: dict[str, pd.DataFrame], config: dict[str, Any], output_path: Path) -> None:
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for name, frame in frames.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    workbook = load_workbook(output_path)
    for name, frame in frames.items():
        sheet_name = name[:31]
        worksheet = workbook[sheet_name]
        _apply_threshold_style(worksheet, frame, config["presets"][name])
    workbook.save(output_path)


def _build_group_sheet(frame: pd.DataFrame, peer_df: pd.DataFrame, peer_group: str, benchmark_id: Any | None) -> pd.DataFrame:
    pivot_values = peer_df[peer_df["peer_group_name"] == peer_group].pivot_table(
        index=["company_id", "year"], columns="metric", values="value"
    )
    pivot_ranks = peer_df[peer_df["peer_group_name"] == peer_group].pivot_table(
        index=["company_id", "year"], columns="metric", values="percentile_rank"
    )
    pivot_values.columns = [str(col) for col in pivot_values.columns]
    pivot_ranks.columns = [f"{col} percentile" for col in pivot_ranks.columns]
    data = pivot_values.join(pivot_ranks, how="outer")
    company_names = frame.set_index("company_id").get("company_name") if "company_name" in frame.columns else None
    data = data.reset_index()
    if company_names is not None:
        data["company_name"] = data["company_id"].map(company_names)
    cols = ["company_id"]
    if company_names is not None:
        cols.append("company_name")
    return data[cols + [c for c in data.columns if c not in cols]]


def _style_peer_sheet(worksheet: Any, benchmark_id: Any | None) -> None:
    header = [cell.value for cell in next(worksheet.iter_rows(min_row=1, max_row=1))]
    percentile_cols = [idx + 1 for idx, heading in enumerate(header) if isinstance(heading, str) and heading.endswith(" percentile")]
    company_id_col = next((idx + 1 for idx, heading in enumerate(header) if heading == "company_id"), None)
    for row in worksheet.iter_rows(min_row=2, values_only=False):
        company_id = row[company_id_col - 1].value if company_id_col is not None else None
        if benchmark_id is not None and company_id == benchmark_id:
            for cell in row:
                cell.fill = BENCHMARK_FILL
        for col_idx in percentile_cols:
            cell = row[col_idx - 1]
            if cell.value is None:
                continue
            try:
                pct = float(cell.value)
            except (TypeError, ValueError):
                continue
            if pct >= 0.75:
                cell.fill = GREEN_FILL
            elif pct <= 0.25:
                cell.fill = RED_FILL
            else:
                cell.fill = YELLOW_FILL


def write_peer_comparison_excel(
    company_data: pd.DataFrame,
    peer_percentiles: pd.DataFrame,
    peer_groups: pd.DataFrame,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    group_names = [grp for grp in sorted(peer_groups["peer_group_name"].dropna().unique())]
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for group in group_names:
            benchmark_id = None
            if "benchmark_company_id" in peer_groups.columns:
                benchmark_id = peer_groups.loc[peer_groups["peer_group_name"] == group, "benchmark_company_id"].dropna().iloc[0] if not peer_groups.loc[peer_groups["peer_group_name"] == group, "benchmark_company_id"].dropna().empty else None
            group_df = _build_group_sheet(company_data, peer_percentiles, group, benchmark_id)
            if group_df.empty:
                continue
            group_df.to_excel(writer, sheet_name=group[:31], index=False)
    workbook = load_workbook(output_path)
    for group in group_names:
        if group[:31] not in workbook.sheetnames:
            continue
        worksheet = workbook[group[:31]]
        benchmark_id = None
        if "benchmark_company_id" in peer_groups.columns:
            ids = peer_groups.loc[peer_groups["peer_group_name"] == group, "benchmark_company_id"].dropna()
            benchmark_id = ids.iloc[0] if not ids.empty else None
        _style_peer_sheet(worksheet, benchmark_id)
    workbook.save(output_path)


def _sanitize_name(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in " _-" else "_" for ch in str(name)).strip().replace(" ", "_")


def generate_radar_charts(
    company_data: pd.DataFrame,
    peer_percentiles: pd.DataFrame,
    peer_groups: pd.DataFrame,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics = [
        "return_on_equity_pct",
        "return_on_capital_employed_pct",
        "net_profit_margin_pct",
        "debt_to_equity",
        "free_cash_flow_cr",
        "pat_cagr_5yr",
        "revenue_cagr_5yr",
        "composite_quality_score",
    ]
    latest_data = company_data.sort_values("year").groupby("company_id", as_index=False).last()
    for company_id, company_row in latest_data.iterrows():
        company_id_value = company_row["company_id"]
        peer_group = peer_groups.loc[peer_groups["company_id"] == company_id_value, "peer_group_name"].dropna()
        if peer_group.empty:
            reference = latest_data[metrics].mean(skipna=True)
            group_name = "No Peer Group"
        else:
            group_name = peer_group.iloc[0]
            group_ids = peer_groups.loc[peer_groups["peer_group_name"] == group_name, "company_id"].unique()
            reference = latest_data[latest_data["company_id"].isin(group_ids)][metrics].mean(skipna=True)
        company_values = [company_row.get(metric, 0.0) or 0.0 for metric in metrics]
        reference_values = [reference.get(metric, 0.0) or 0.0 for metric in metrics]
        angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
        values = company_values + [company_values[0]]
        benchmark_values = reference_values + [reference_values[0]]
        angles += angles[:1]
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"}, figsize=(8, 6))
        ax.plot(angles, values, color="tab:blue", linewidth=2, label="Company")
        ax.fill(angles, values, color="tab:blue", alpha=0.25)
        ax.plot(angles, benchmark_values, color="tab:orange", linewidth=2, linestyle="--", label="Peer Avg")
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([metric.replace("_", " ").title() for metric in metrics], fontsize=9)
        ax.set_rlabel_position(180 / len(metrics))
        ax.set_title(f"{company_row.get('company_name', company_id_value)} ({group_name})", fontsize=12)
        ax.legend(loc="upper right", bbox_to_anchor=(1.2, 1.05))
        chart_file = output_dir / f"{company_id_value}_{_sanitize_name(company_row.get('company_name', company_id_value))}_radar.png"
        fig.tight_layout()
        fig.savefig(chart_file, dpi=150)
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sprint3 screener and peer analytics runner")
    parser.add_argument("--input", required=True, help="Path to company-year financial ratios CSV")
    parser.add_argument("--peer-groups", required=True, help="Path to peer_groups.xlsx")
    parser.add_argument("--db", default=str(DB_PATH), help="SQLite database path")
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Directory for XLSX outputs")
    parser.add_argument("--reports-dir", default=str(REPORTS_DIR), help="Directory for chart outputs")
    args = parser.parse_args()

    company_data = load_company_data(Path(args.input))
    peer_groups = load_peer_groups(Path(args.peer_groups))
    config = load_config(CONFIG_PATH)
    presets = create_preset_dataframes(company_data, config)

    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    write_screener_output(presets, config, Path(args.output_dir) / "screener_output.xlsx")
    peer_percentiles = compute_peer_percentiles(company_data, peer_groups)
    write_peer_percentiles_sqlite(peer_percentiles, Path(args.db))
    write_peer_comparison_excel(company_data, peer_percentiles, peer_groups, Path(args.output_dir) / "peer_comparison.xlsx")
    generate_radar_charts(company_data, peer_percentiles, peer_groups, RADAR_DIR)

    print(f"Wrote screener_output.xlsx to {args.output_dir}")
    print(f"Wrote peer_comparison.xlsx to {args.output_dir}")
    print(f"Wrote radar charts to {RADAR_DIR}")
    print(f"Wrote peer_percentiles table to {args.db}")


if __name__ == "__main__":
    main()
