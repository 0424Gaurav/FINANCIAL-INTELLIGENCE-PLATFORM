# Sprint 5: Cash Flow Intelligence + Reports + NLP

**Days 29-35 | Target: 70 Story Points | Epics 07, 08 & 09**

## Sprint Goal

By end of Sprint 5:
- **NLP Module**: Auto-generate pros and cons for all 92 companies with confidence scores
- **Cash Flow Intelligence**: Classify companies by CFO quality, CapEx intensity, and capital allocation
- **PDF Reports**: Generate 92 company tearsheets + 11 sector PDFs + 1 portfolio summary with zero layout errors

## Deliverables

### Output Files
- `output/analysis_parsed.csv` — Structured CAGR numbers from analysis.xlsx
- `output/pros_cons_generated.csv` — Pros and cons for all 92 companies
- `output/cashflow_intelligence.xlsx` — CFO quality, CapEx intensity, distress flags
- `output/distress_alerts.csv` — Companies flagged with distress signal
- `output/skipped_tearsheets.csv` — Companies with insufficient data

### Reports
- `reports/tearsheets/*_tearsheet.pdf` — 92 company 2-page PDFs
- `reports/sector/*_sector_report.pdf` — 11 sector summary PDFs
- `reports/portfolio/portfolio_summary.pdf` — 1-page-per-company summary

### Source Code
- `src/nlp/parser.py` — Text field extraction with regex
- `src/nlp/pros_cons_generator.py` — 24 rules (12 pro + 12 con)
- `src/analytics/cashflow_kpis.py` — CFO quality, CapEx, distress detection
- `src/reports/tearsheet.py` — 2-page company PDF template
- `src/reports/sector_report.py` — Sector PDF generation
- `src/reports/batch_generator.py` — Batch orchestration

## Usage

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run All Days (29-35)
```bash
python run_sprint5.py --financial-file data.csv --analysis-file analysis.xlsx
```

### Run Specific Day
```bash
# Day 29: NLP Parser
python run_sprint5.py --analysis-file analysis.xlsx --computed-ratios ratios.csv --day 29

# Day 30: Pros/Cons Generator
python run_sprint5.py --financial-file data.csv --day 30

# Day 31: Cash Flow Intelligence
python run_sprint5.py --financial-file data.csv --day 31

# Days 33-35: PDF Reports
python run_sprint5.py --financial-file data.csv --day 33
```

### Direct Module Usage

#### Day 29: Parse Analysis Text
```python
from src.nlp.parser import parse_analysis_and_generate_outputs

parse_analysis_and_generate_outputs(
    'data/analysis.xlsx',
    'data/computed_ratios.csv',
    'output'
)
```

#### Day 30: Generate Pros/Cons
```python
from src.nlp.pros_cons_generator import generate_pros_cons_and_save

generate_pros_cons_and_save(
    'data/financial_data.csv',
    'output'
)
```

#### Day 31: Analyze Cash Flow
```python
from src.analytics.cashflow_kpis import analyze_cashflow_and_save

analyze_cashflow_and_save(
    'data/financial_data.csv',
    'output'
)
```

#### Days 33-35: Generate Tearsheets
```python
from src.reports.batch_generator import BatchReportGenerator
import pandas as pd

df = pd.read_csv('data/financial_data.csv')
pros_cons = pd.read_csv('output/pros_cons_generated.csv')

generator = BatchReportGenerator('reports')
generator.generate_all_reports(df, pros_cons)
```

## Exit Criteria (Definition of Done)

- [ ] `pros_cons_generated.csv` has ≥1 pro and ≥1 con for every company
- [ ] All 92 tearsheets exist in `reports/tearsheets/` and are ≥30 KB each
- [ ] Visual review of 5 tearsheets confirms no text overflow and no blank pages
- [ ] `cashflow_intelligence.xlsx` has 92 rows with all required columns
- [ ] `output/distress_alerts.csv` lists all companies with distress signals
- [ ] `output/capital_allocation_summary.csv` shows distribution of patterns
- [ ] `reports/sector/` contains 11 sector PDFs
- [ ] `reports/portfolio/portfolio_summary.pdf` has one page per company in alphabetical order
- [ ] Sprint 5 review meeting completed and signed off

## Key Features

### NLP Module (Days 29-30)
- **Regex Parser**: Extracts period and percentage from text like "10 Years: 21.0%"
- **12 Pro Rules**: High ROE, strong FCF, debt-free, revenue growth, etc.
- **12 Con Rules**: High leverage, negative FCF, margin pressure, low returns, etc.
- **Confidence Scoring**: Only includes rules with >60% confidence
- **Validation**: Cross-checks parsed CAGR against computed values, flags divergence >5%

### Cash Flow Intelligence (Day 31)
- **CFO Quality**: High (>1.0), Moderate (0.5-1.0), or Accrual Risk (<0.5)
- **CapEx Intensity**: Asset Light (<3%), Moderate (3-8%), or Capital Intensive (>8%)
- **Distress Signal**: CFO < 0 AND CFF > 0 (burning cash while raising financing)
- **Deleveraging**: CFF < 0 AND borrowings declining YoY
- **Capital Allocation Classification**: 8 patterns from cash flow signs

### PDF Tearsheets (Days 33-35)
- **Page 1**: Navy header, 6 KPI tiles, 10-year charts, ROE/ROCE dual-axis
- **Page 2**: Balance sheet composition, cash flow waterfall, pros/cons, capital allocation badge
- **Text Wrapping**: All columns use WORDWRAP to prevent overflow
- **Batch Generation**: All 92 companies with error handling and file validation
- **Sector Reports**: Summary metrics + company listings for each of 11 sectors
- **Portfolio Summary**: Alphabetical by ticker with trend indicators

## Data Requirements

Input files should have columns:
- `company_id`, `ticker`, `company_name`, `sector`
- Financial metrics: `return_on_equity_pct`, `return_on_capital_employed_pct`, `operating_profit_margin_pct`, etc.
- Cash flow fields: `cash_from_operations_cr`, `free_cash_flow_cr`, `investing_activity`, `financing_activity`
- Growth metrics: `revenue_cagr_5yr`, `pat_cagr_5yr`, `eps_cagr_5yr`
- Capital structure: `debt_to_equity`, `total_debt_cr`, `interest_coverage`, `dividend_payout_ratio_pct`

## Testing

To test with sample data:
```bash
python -m pytest tests/ -v
```

## Notes

- Minimum 3 years of data required for tearsheet generation
- Companies with <3 years data are skipped and logged
- All PDFs validated for minimum 30 KB file size
- Distress companies automatically flagged for review
- All metrics rounded to 1-2 decimal places for readability
