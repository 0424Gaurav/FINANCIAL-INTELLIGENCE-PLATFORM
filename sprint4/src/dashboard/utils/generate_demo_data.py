from __future__ import annotations

import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True, parents=True)

SECTORS = [
    ("Information Technology", ["Software", "IT Services"]),
    ("Financials", ["Banks", "NBFC"]),
    ("Consumer Goods", ["FMCG", "Personal Care"]),
    ("Energy", ["Oil & Gas", "Renewables"]),
    ("Healthcare", ["Pharma", "Healthcare Services"]),
    ("Materials", ["Chemicals", "Metals"]),
    ("Industrials", ["Capital Goods", "Engineering"]),
    ("Telecom", ["Telecom Services", "Equipment"]),
    ("Utilities", ["Power Generation", "Water"]),
    ("Automobiles", ["Passenger Vehicles", "Auto Components"]),
    ("Retail", ["E-Commerce", "Brick & Mortar"]),
]

PEER_GROUPS = [
    "IT Leaders",
    "Banking & NBFC",
    "FMCG Champions",
    "Energy Producers",
    "Healthcare Innovators",
    "Material Makers",
    "Industrial Builders",
    "Telecom Players",
    "Utility Providers",
    "Auto Manufacturers",
    "Retail Growth",
]

CAPITAL_PATTERNS = [
    "Reinvestor",
    "Shareholder Returns",
    "Liquidating Assets",
    "Distress Signal",
    "Growth Funded by Debt",
    "Cash Accumulator",
    "Pre-Revenue",
    "Mixed",
]

YEARS = list(range(2015, 2025))


def build_companies() -> pd.DataFrame:
    companies = []
    company_id = 1
    sector_index = 0
    while company_id <= 92:
        sector, subsectors = SECTORS[sector_index % len(SECTORS)]
        ticker = f"CMP{company_id:03d}"
        name = f"{sector.split()[0]} {ticker[3:]} Ltd"
        subsector = random.choice(subsectors)
        about = f"{name} is a leading firm in {subsector} within the {sector} sector."
        market_cap_cr = round(150 + random.random() * 1200, 2)
        peer_group = random.choice(PEER_GROUPS)
        pattern = random.choice(CAPITAL_PATTERNS)
        companies.append(
            {
                "company_id": company_id,
                "ticker": ticker,
                "company_name": name,
                "sector": sector,
                "sub_sector": subsector,
                "about": about,
                "peer_group": peer_group,
                "market_cap_cr": market_cap_cr,
                "capital_allocation_pattern": pattern,
            }
        )
        company_id += 1
        sector_index += 1
    return pd.DataFrame(companies)


def build_financials(companies: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, comp in companies.iterrows():
        revenue = 500 + random.random() * 1500
        net_profit_margin = 0.08 + random.random() * 0.17
        debt_ratio = 0.05 + random.random() * 0.45
        pb = 1.0 + random.random() * 5.0
        pe = 10 + random.random() * 30
        dividend_yield = random.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
        for year in YEARS:
            revenue *= 1 + random.uniform(0.02, 0.20)
            operating_profit = revenue * (0.12 + random.uniform(-0.02, 0.08))
            net_profit = revenue * net_profit_margin * (0.9 + random.uniform(-0.1, 0.1))
            equity = revenue * random.uniform(0.18, 0.32)
            reserves = equity * random.uniform(0.15, 0.35)
            borrowings = equity * debt_ratio
            total_assets = equity + reserves + borrowings + revenue * 0.1
            other_income = revenue * random.uniform(0.005, 0.02)
            interest = borrowings * random.uniform(0.04, 0.10)
            investments = revenue * random.uniform(0.02, 0.08)
            cfo = operating_profit + random.uniform(-0.05, 0.05) * revenue
            cfi = -investments
            cff = borrowings * random.uniform(-0.03, 0.04)
            market_cap = float(comp["market_cap_cr"])
            pe_ratio = pe * random.uniform(0.85, 1.15)
            pb_ratio = pb * random.uniform(0.9, 1.1)
            metric_price = max(1.0, revenue * 2 / market_cap)
            eps = max(0.5, net_profit / 20)
            rows.append(
                {
                    "company_id": comp["company_id"],
                    "ticker": comp["ticker"],
                    "company_name": comp["company_name"],
                    "sector": comp["sector"],
                    "broad_sector": comp["sector"],
                    "year": year,
                    "revenue": round(revenue, 2),
                    "net_profit": round(net_profit, 2),
                    "operating_profit": round(operating_profit, 2),
                    "ebit": round(operating_profit * 0.95, 2),
                    "equity_capital": round(equity, 2),
                    "reserves": round(reserves, 2),
                    "borrowings": round(borrowings, 2),
                    "total_assets": round(total_assets, 2),
                    "other_income": round(other_income, 2),
                    "interest": round(interest, 2),
                    "investments": round(investments, 2),
                    "operating_activity": round(cfo + random.uniform(-20, 20), 2),
                    "investing_activity": round(cfi, 2),
                    "cash_from_operations": round(cfo, 2),
                    "cash_from_investing": round(cfi, 2),
                    "cash_from_financing": round(cff, 2),
                    "pat": round(net_profit, 2),
                    "eps": round(eps, 2),
                    "book_value_per_share": round(equity / 5.0, 2),
                    "dividend_payout_ratio_pct": round(min(80.0, dividend_yield * 12), 2),
                    "total_debt": round(borrowings, 2),
                    "price_earnings": round(pe_ratio, 2),
                    "price_to_book": round(pb_ratio, 2),
                    "dividend_yield_pct": round(dividend_yield, 2),
                    "market_cap_cr": market_cap,
                    "roce_percentage": round((operating_profit / (equity + reserves + borrowings)) * 100, 2),
                    "roe_percentage": round((net_profit / (equity + reserves)) * 100, 2),
                }
            )
    return pd.DataFrame(rows)


def build_peers(companies: pd.DataFrame) -> pd.DataFrame:
    return companies[["company_id", "peer_group"]].rename(columns={"peer_group": "peer_group_name"})


def build_reports(companies: pd.DataFrame) -> pd.DataFrame:
    reports = []
    for _, row in companies.iterrows():
        for year in range(2021, 2025):
            available = random.choice([True, True, False])
            url = f"https://example.com/reports/{row['ticker']}_{year}.pdf"
            reports.append(
                {
                    "ticker": row["ticker"],
                    "year": year,
                    "url": url,
                    "available": available,
                }
            )
    return pd.DataFrame(reports)


def build_market_cap(companies: pd.DataFrame, financials: pd.DataFrame) -> pd.DataFrame:
    latest = financials.sort_values("year").groupby("company_id").last().reset_index()
    rows = []
    for _, comp in companies.iterrows():
        latest_row = latest[latest["company_id"] == comp["company_id"]].iloc[0]
        fcf = latest_row["cash_from_operations"] + latest_row["cash_from_investing"]
        rows.append(
            {
                "company_id": comp["company_id"],
                "ticker": comp["ticker"],
                "company_name": comp["company_name"],
                "sector": comp["sector"],
                "P/E": latest_row["price_earnings"],
                "P/B": latest_row["price_to_book"],
                "EV/EBITDA": round(latest_row["market_cap_cr"] / max(1.0, latest_row["ebit"]), 2),
                "FCF": round(fcf, 2),
                "market_cap_crore": comp["market_cap_cr"],
            }
        )
    result = pd.DataFrame(rows)
    result["FCF_yield_pct"] = (result["FCF"] / result["market_cap_crore"]) * 100
    return result


def save_data() -> None:
    companies = build_companies()
    financials = build_financials(companies)
    peers = build_peers(companies)
    reports = build_reports(companies)
    market_cap = build_market_cap(companies, financials)

    companies.to_csv(DATA_DIR / "companies.csv", index=False)
    financials.to_csv(DATA_DIR / "financials.csv", index=False)
    peers.to_csv(DATA_DIR / "peers.csv", index=False)
    reports.to_csv(DATA_DIR / "annual_reports.csv", index=False)
    market_cap.to_excel(DATA_DIR / "market_cap.xlsx", index=False)

    print("Generated demo data in", DATA_DIR)


if __name__ == "__main__":
    random.seed(42)
    save_data()
