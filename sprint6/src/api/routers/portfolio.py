"""Portfolio distribution endpoint."""
from fastapi import APIRouter
from ..data import latest, load_data, records
router = APIRouter(tags=["portfolio"])
@router.get("/portfolio/stats")
def stats():
    """Return P10–P90 distribution statistics for core latest metrics."""
    _, financials, *_ = load_data(); frame = latest(financials); metrics = ["roe_percentage","roce_percentage","debt_to_equity","price_earnings","price_to_book","dividend_yield_pct","operating_profit_margin_pct","revenue","net_profit","fcf"]
    result = frame[metrics].quantile([.1,.25,.5,.75,.9]).T.rename(columns={.1:"P10",.25:"P25",.5:"P50",.75:"P75",.9:"P90"}).reset_index(names="kpi")
    return records(result)
