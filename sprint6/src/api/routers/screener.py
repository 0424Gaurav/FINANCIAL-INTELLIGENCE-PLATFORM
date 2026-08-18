"""Screener endpoint."""
from fastapi import APIRouter, HTTPException
from ..data import latest, load_data, records
router = APIRouter(tags=["screener"])

@router.get("/screener")
def screener(min_roe: float | None = None, max_de: float | None = None, min_fcf: float | None = None, sector: str | None = None, min_rev_cagr_5yr: float | None = None, min_pat_cagr_5yr: float | None = None, max_pe: float | None = None):
    """Filter and rank companies by current financial metrics."""
    if min_roe is not None and min_roe < 0: raise HTTPException(400, "min_roe must be non-negative")
    if max_de is not None and max_de < 0: raise HTTPException(400, "max_de must be non-negative")
    companies, financials, *_ = load_data(); frame = companies.merge(latest(financials), on=["company_id","ticker","company_name","sector"], suffixes=("", "_latest"))
    if min_roe is not None: frame = frame[frame.roe_percentage >= min_roe]
    if max_de is not None: frame = frame[frame.debt_to_equity <= max_de]
    if min_fcf is not None: frame = frame[frame.fcf >= min_fcf]
    if max_pe is not None: frame = frame[frame.price_earnings <= max_pe]
    if sector: frame = frame[frame.sector.str.casefold() == sector.casefold()]
    return records(frame.sort_values("roe_percentage", ascending=False))
