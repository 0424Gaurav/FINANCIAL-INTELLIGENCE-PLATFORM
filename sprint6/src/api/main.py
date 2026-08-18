"""FastAPI application entry point."""
from time import perf_counter
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from .routers import companies, documents, health, peers, portfolio, screener, sectors, valuation

app = FastAPI(title="BlueStocks API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

@app.middleware("http")
async def log_request(request: Request, call_next):
    """Log each request method, route, and response duration."""
    started = perf_counter(); response = await call_next(request); print(f"{request.method} {request.url.path} {response.status_code} {(perf_counter()-started)*1000:.1f}ms"); return response

for route_module in (health, companies, screener, sectors, peers, valuation, portfolio, documents):
    app.include_router(route_module.router, prefix="/api/v1")
