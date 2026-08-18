"""Sector aggregate routes."""
from fastapi import APIRouter, HTTPException
from ..data import latest, load_data, records
router = APIRouter(tags=["sectors"])

@router.get("/sectors")
def sectors():
    """Return one aggregate summary for every sector."""
    companies, financials, *_ = load_data(); frame = companies.merge(latest(financials), on=["company_id","ticker","company_name","sector"], suffixes=("", "_latest"))
    result = frame.groupby("sector").agg(company_count=("company_id","count"), median_roe=("roe_percentage","median"), median_pe=("price_earnings","median"), median_de=("debt_to_equity","median")).reset_index()
    return records(result)

@router.get("/sectors/{sector}/companies")
def sector_companies(sector: str):
    """Return companies and latest KPIs in a named sector."""
    companies, financials, *_ = load_data(); frame = companies.merge(latest(financials), on=["company_id","ticker","company_name","sector"], suffixes=("", "_latest")); frame = frame[frame.sector.str.casefold() == sector.casefold()]
    if frame.empty: raise HTTPException(404, "Unknown sector")
    return records(frame)
