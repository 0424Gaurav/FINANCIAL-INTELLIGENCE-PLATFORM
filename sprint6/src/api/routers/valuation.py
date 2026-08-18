"""Historical market valuation endpoint."""
from fastapi import APIRouter, HTTPException
from ..data import load_data, records
router = APIRouter(tags=["valuation"])
@router.get("/market-cap/{ticker}")
def market_cap(ticker: str):
    """Return available historical valuation multiples for a ticker."""
    *_, valuation = load_data(); frame = valuation[valuation.ticker.astype(str).str.upper() == ticker.upper()] if "ticker" in valuation else valuation.iloc[0:0]
    if frame.empty: raise HTTPException(404, "Ticker not found")
    return records(frame)
