"""Reproducible KMeans clustering and portfolio diagnostic outputs."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

FEATURES = ["return_on_equity_pct", "debt_to_equity", "revenue_cagr_5yr", "fcf_cagr_5yr", "operating_profit_margin_pct"]


def latest_company_metrics(data_dir: Path) -> pd.DataFrame:
    """Return one calculated KPI row for every company in the source data."""
    companies = pd.read_csv(data_dir / "companies.csv")
    financials = pd.read_csv(data_dir / "financials.csv")
    latest = financials.sort_values("year").groupby("company_id", as_index=False).last()
    latest["debt_to_equity"] = latest["borrowings"] / (latest["equity_capital"] + latest["reserves"])
    latest["operating_profit_margin_pct"] = latest["operating_profit"] / latest["revenue"] * 100
    latest["return_on_equity_pct"] = latest["roe_percentage"]
    for column, source in (("revenue_cagr_5yr", "revenue"), ("fcf_cagr_5yr", "cash_from_operations")):
        prior = financials.sort_values("year").groupby("company_id").nth(-6).reset_index()[["company_id", source]]
        prior = prior.rename(columns={source: "prior"})
        latest = latest.merge(prior, on="company_id", how="left")
        latest[column] = np.where(
            (latest["prior"] > 0) & (latest[source] > 0),
            ((latest[source] / latest["prior"]) ** (1 / 5) - 1) * 100,
            np.nan,
        )
        latest = latest.drop(columns="prior")
    return companies.merge(latest, on=["company_id", "ticker", "company_name", "sector"], how="left")


def run_clustering(data_dir: Path, output_dir: Path, reports_dir: Path) -> pd.DataFrame:
    """Create labelled clusters, diagnostics, and portfolio statistics."""
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)
    frame = latest_company_metrics(data_dir)
    for feature in FEATURES:
        frame[feature] = frame.groupby("sector")[feature].transform(lambda values: values.fillna(values.median()))
        frame[feature] = frame[feature].fillna(frame[feature].median())
    scaled = StandardScaler().fit_transform(frame[FEATURES])
    model = KMeans(n_clusters=5, random_state=42, n_init=20).fit(scaled)
    frame["cluster_id"] = model.labels_
    frame["distance_from_centroid"] = model.transform(scaled).min(axis=1)
    profile = frame.groupby("cluster_id")[FEATURES].agg(["mean", "median"])
    quality = frame.groupby("cluster_id")[FEATURES].mean()
    ordered = quality.assign(score=quality["return_on_equity_pct"] + quality["revenue_cagr_5yr"] + quality["fcf_cagr_5yr"] - quality["debt_to_equity"] * 10).sort_values("score").index.tolist()
    labels = ["Distressed or Turnaround", "Value Cyclicals", "Defensive Dividend Payers", "Emerging Growth", "High-Quality Compounders"]
    names = dict(zip(ordered, labels))
    frame["cluster_name"] = frame["cluster_id"].map(names)
    frame[["company_id", "cluster_id", "cluster_name", "distance_from_centroid"]].to_csv(output_dir / "cluster_labels.csv", index=False)
    profile.to_csv(output_dir / "cluster_profile.csv")
    inertias = [KMeans(n_clusters=k, random_state=42, n_init=20).fit(scaled).inertia_ for k in range(2, 11)]
    plt.figure(figsize=(7, 4)); plt.plot(range(2, 11), inertias, marker="o"); plt.xlabel("k"); plt.ylabel("Inertia"); plt.title("KMeans elbow curve"); plt.tight_layout(); plt.savefig(reports_dir / "elbow_plot.png", dpi=160); plt.close()
    numeric = frame.select_dtypes("number").drop(columns=["company_id", "cluster_id"], errors="ignore").iloc[:, :10]
    plt.figure(figsize=(11, 8)); sns.heatmap(numeric.corr(), annot=True, fmt=".2f", cmap="vlag", center=0); plt.tight_layout(); plt.savefig(reports_dir / "correlation_heatmap.png", dpi=160); plt.close()
    z = frame.groupby("sector")[FEATURES].transform(lambda values: (values - values.mean()) / values.std(ddof=0))
    flagged = frame.loc[(z.abs() > 3).any(axis=1), ["company_id", "ticker", "company_name", "sector"]].copy()
    flagged["outlier_metrics"] = z.loc[flagged.index].apply(lambda row: ", ".join(row.index[row.abs() > 3]), axis=1)
    flagged.to_csv(output_dir / "outlier_report.csv", index=False)
    stats = frame.select_dtypes("number").quantile([.1, .25, .5, .75, .9]).T.rename(columns={.1:"P10", .25:"P25", .5:"P50", .75:"P75", .9:"P90"})
    stats["Mean"] = frame[stats.index].mean(); stats["Std"] = frame[stats.index].std()
    stats.reset_index(names="kpi").to_csv(output_dir / "portfolio_stats.csv", index=False)
    return frame


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    run_clustering(root.parent / "sprint4" / "data", root / "output", root / "reports")
