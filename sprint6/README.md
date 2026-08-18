# BlueStocks Sprint 6

Sprint 6 provides reproducible five-archetype KMeans clustering and the 16-endpoint BlueStocks REST API.

## Setup and run

```powershell
python -m pip install -r requirements.txt
python -m src.analytics.clustering
uvicorn src.api.main:app --port 8000
python export_openapi.py
```

The application reads the shared Sprint 4 company data at `../sprint4/data`. Visit `/docs` for interactive API documentation. All endpoints are prefixed with `/api/v1`; for example, `GET /api/v1/companies/TCS`.

## Outputs

`python -m src.analytics.clustering` writes `output/cluster_labels.csv`, `output/cluster_profile.csv`, `output/outlier_report.csv`, `output/portfolio_stats.csv`, and the elbow and correlation plots in `reports/`.
