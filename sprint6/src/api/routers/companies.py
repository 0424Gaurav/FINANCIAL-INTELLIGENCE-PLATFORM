"""Company profile and financial history routes."""
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from ..data import ROOT, latest, load_data, records

router = APIRouter(tags=["companies"])

def _company(ticker: str):
    companies, financials, peers, documents, valuation = load_data()
    row = companies[companies.ticker.str.upper() == ticker.upper()]
    if row.empty: raise HTTPException(404, "Ticker not found")
    return row.iloc[0], financials, peers, documents

def _history(ticker: str, fields: list[str], from_year: int | None, to_year: int | None):
    company, financials, _, _ = _company(ticker)
    frame = financials[financials.company_id == company.company_id].copy()
    if from_year is not None: frame = frame[frame.year >= from_year]
    if to_year is not None: frame = frame[frame.year <= to_year]
    return records(frame[["year", *fields]].sort_values("year"))

@router.get("/companies")
def companies(sector: str | None = None, market_cap_category: str | None = None, search: str | None = None):
    """List companies with optional sector, size, and text filters."""
    all_companies, financials, *_ = load_data(); frame = all_companies.merge(latest(financials)[["company_id", "roe_percentage", "roce_percentage"]], on="company_id")
    if sector: frame = frame[frame.sector.str.casefold() == sector.casefold()]
    if search: frame = frame[frame.company_name.str.contains(search, case=False, na=False) | frame.ticker.str.contains(search, case=False, na=False)]
    if market_cap_category:
        cap = frame.market_cap_cr
        choices = {"large": cap >= 20000, "mid": (cap >= 5000) & (cap < 20000), "small": cap < 5000}
        if market_cap_category.casefold() not in choices: raise HTTPException(400, "market_cap_category must be large, mid, or small")
        frame = frame[choices[market_cap_category.casefold()]]
    return records(frame.rename(columns={"sector":"broad_sector", "roe_percentage":"roe_pct", "roce_percentage":"roce_pct"})[["company_id","ticker","company_name","broad_sector","sub_sector","roe_pct","roce_pct"]])

@router.get("/companies/{ticker}")
def company(ticker: str):
    """Return a company record with its latest KPIs and sector context."""
    row, financials, _, _ = _company(ticker); item = row.to_dict(); item["latest_kpis"] = records(latest(financials)[latest(financials).company_id == row.company_id])[0]; item["sector_data"] = {"sector": row.sector, "sub_sector": row.sub_sector}; return item

@router.get("/companies/{ticker}/pl")
def pl(ticker: str, from_year: int | None = Query(None), to_year: int | None = Query(None)):
    """Return profit-and-loss history."""
    return _history(ticker, ["revenue","operating_profit","net_profit","pat","eps"], from_year, to_year)

@router.get("/companies/{ticker}/bs")
def bs(ticker: str, from_year: int | None = None, to_year: int | None = None):
    """Return balance-sheet history."""
    return _history(ticker, ["equity_capital","reserves","borrowings","total_assets","total_debt"], from_year, to_year)

@router.get("/companies/{ticker}/cashflow")
def cashflow(ticker: str, from_year: int | None = None, to_year: int | None = None):
    """Return cash-flow history."""
    return _history(ticker, ["cash_from_operations","cash_from_investing","cash_from_financing"], from_year, to_year)

@router.get("/companies/{ticker}/ratios")
def ratios(ticker: str, year: int | None = None):
    """Return annual ratio records, optionally for one year."""
    row, financials, _, _ = _company(ticker); frame = financials[financials.company_id == row.company_id].copy()
    if year is not None: frame = frame[frame.year == year]
    frame["debt_to_equity"] = frame.borrowings / (frame.equity_capital + frame.reserves); frame["operating_profit_margin_pct"] = frame.operating_profit / frame.revenue * 100
    return records(frame)

@router.get("/companies/{ticker}/tearsheet")
def tearsheet(ticker: str):
    """Download a generated tearsheet PDF when available."""
    _company(ticker); path = ROOT.parent / "sprint5" / "reports" / "tearsheets" / f"{ticker.upper()}.pdf"
    if not path.exists(): raise HTTPException(404, "Tearsheet not generated")
    return FileResponse(path, media_type="application/pdf", filename=path.name)
