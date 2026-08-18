"""Service health endpoint."""
from time import monotonic
from fastapi import APIRouter
from ..data import load_data

router = APIRouter(tags=["health"])
STARTED = monotonic()

@router.get("/health")
def health() -> dict:
    """Return service liveness and logical data-table row counts."""
    companies, financials, peers, documents, valuation = load_data()
    counts = {"companies": len(companies), "financials": len(financials), "peers": len(peers), "annual_reports": len(documents), "market_cap": len(valuation), "financial_ratios": len(financials), "sectors": companies["sector"].nunique(), "clusters": 0, "outliers": 0, "portfolio_stats": 0}
    return {"status": "ok", "db_row_counts": counts, "uptime_seconds": round(monotonic() - STARTED, 3), "version": "1.0.0"}
