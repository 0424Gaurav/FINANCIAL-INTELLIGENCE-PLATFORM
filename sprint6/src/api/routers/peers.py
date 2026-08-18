"""Peer group and comparison routes."""
from fastapi import APIRouter, HTTPException
from ..data import latest, load_data, records
router = APIRouter(tags=["peers"])
METRICS = ["roe_percentage","roce_percentage","price_earnings","price_to_book","dividend_yield_pct","debt_to_equity","operating_profit_margin_pct","market_cap_cr"]

def _group(name: str):
    companies, financials, peers, *_ = load_data(); frame = peers.merge(companies, on="company_id").merge(latest(financials), on=["company_id","ticker","company_name","sector"], suffixes=("", "_latest")); frame = frame[frame.peer_group_name.str.casefold() == name.casefold()].copy()
    if frame.empty: raise HTTPException(404, "Unknown peer group")
    return frame

@router.get("/peers/{group_name}")
def peer_group(group_name: str):
    """Return peer companies with percentile ranks across eight metrics."""
    frame = _group(group_name)
    for metric in METRICS: frame[f"{metric}_percentile"] = frame[metric].rank(pct=True) * 100
    return records(frame)

@router.get("/companies/{ticker}/peers/compare")
def compare(ticker: str):
    """Return radar-chart values for a company and its peer average."""
    companies, financials, peers, *_ = load_data(); selected = companies[companies.ticker.str.upper() == ticker.upper()]
    if selected.empty: raise HTTPException(404, "Ticker not found")
    group = peers[peers.company_id == selected.iloc[0].company_id].peer_group_name.iloc[0]; frame = _group(group); current = frame[frame.ticker.str.upper() == ticker.upper()].iloc[0]
    return {"peer_group": group, "axes": METRICS, "company": {m: current[m] for m in METRICS}, "peer_average": {m: frame[m].mean() for m in METRICS}, "benchmark_company": frame.sort_values("roe_percentage", ascending=False).iloc[0].ticker}
