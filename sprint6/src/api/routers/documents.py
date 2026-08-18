"""Annual-report link endpoint."""
from fastapi import APIRouter, HTTPException
from ..data import load_data, records
router = APIRouter(tags=["documents"])
@router.get("/companies/{ticker}/documents")
def documents(ticker: str):
    """Return annual report links and their source availability status."""
    companies, _, _, docs, _ = load_data(); match = companies[companies.ticker.str.upper() == ticker.upper()]
    if match.empty: raise HTTPException(404, "Ticker not found")
    frame = docs[docs.ticker.str.upper() == ticker.upper()].copy(); frame["is_url_valid"] = frame["available"].astype(bool)
    return records(frame)
