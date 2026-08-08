"""
Sprint 5 Implementation Summary
Complete codebase for Days 29-35: NLP, Cash Flow Intelligence, and Report Generation
"""

# ============================================================================
# SPRINT 5 STRUCTURE AND DELIVERABLES
# ============================================================================

PROJECT_STRUCTURE = """
sprint5/
├── src/
│   ├── nlp/
│   │   ├── __init__.py
│   │   ├── parser.py                 ← Day 29: Text parser with regex extraction
│   │   └── pros_cons_generator.py    ← Day 30: 24-rule pros/cons engine
│   │
│   ├── analytics/
│   │   ├── __init__.py
│   │   └── cashflow_kpis.py          ← Day 31: CFO quality, CapEx, distress signals
│   │
│   └── reports/
│       ├── __init__.py
│       ├── tearsheet.py               ← Day 33: 2-page company PDF template
│       ├── sector_report.py           ← Day 34: Sector summary PDFs
│       └── batch_generator.py         ← Days 33-35: Batch orchestration
│
├── output/                            ← CSV/Excel outputs
│   ├── analysis_parsed.csv            ← Parsed CAGR from text
│   ├── pros_cons_generated.csv        ← All pros/cons with confidence
│   ├── cashflow_intelligence.xlsx     ← CFO quality, CapEx, distress flags
│   ├── distress_alerts.csv            ← Distressed companies
│   ├── cagr_validation.csv            ← Cross-validation results
│   ├── parse_failures.csv             ← Unparseable text entries
│   ├── capital_allocation_summary.csv ← Pattern distribution
│   └── skipped_tearsheets.csv         ← Companies with insufficient data
│
├── reports/
│   ├── tearsheets/                    ← 92 company 2-page PDFs
│   │   ├── TCS_tearsheet.pdf
│   │   ├── HDFCBANK_tearsheet.pdf
│   │   └── ...
│   │
│   ├── sector/                        ← 11 sector summary PDFs
│   │   ├── IT_sector_report.pdf
│   │   ├── Banking_sector_report.pdf
│   │   └── ...
│   │
│   └── portfolio/
│       └── portfolio_summary.pdf      ← 1-page-per-company alphabetical summary
│
├── notebooks/                         ← Exploratory analysis & testing
├── db/
│   └── schema.sql                     ← Database schema reference
│
├── run_sprint5.py                     ← Main orchestrator
├── requirements.txt                   ← Dependencies
└── README.md                          ← Full documentation
"""

# ============================================================================
# DAY 29: NLP ANALYSIS TEXT PARSER
# ============================================================================

DAY_29_SUMMARY = """
OBJECTIVE: Extract CAGR and growth metrics from text fields using regex

FEATURES:
  ✓ Regex pattern: (\d+)\s*Years?:?\s*([\d.]+)%
    Extracts: period (e.g., 10) and value (e.g., 21.0) from "10 Years: 21%"
  
  ✓ Target fields:
    - compounded_sales_growth  → revenue_cagr
    - compounded_profit_growth → pat_cagr
    - stock_price_cagr         → eps_cagr
    - roe                      → roe (special handling)
  
  ✓ Cross-validation:
    - Compares parsed CAGR against computed values from Ratio Engine
    - Flags divergence > 5% for manual review
    - Generates validation report with all mismatches
  
  ✓ Logging:
    - Parse failures logged to output/parse_failures.csv
    - Validation failures logged to output/cagr_validation.csv

OUTPUTS:
  - output/analysis_parsed.csv (columns: company_id, metric_type, period_years, value_pct, raw_text)
  - output/parse_failures.csv
  - output/cagr_validation.csv

KEY CLASSES:
  - AnalysisTextParser: Main parser with regex extraction and cross-validation
  - parse_analysis_and_generate_outputs(): Convenience function

USAGE:
  from src.nlp.parser import parse_analysis_and_generate_outputs
  parse_analysis_and_generate_outputs('analysis.xlsx', 'computed_ratios.csv', 'output')
"""

# ============================================================================
# DAY 30: AUTO PROS/CONS GENERATOR
# ============================================================================

DAY_30_SUMMARY = """
OBJECTIVE: Generate pros and cons for all 92 companies using 24 financial rules

PRO RULES (12):
  1. ROE > 20% for 3+ years → "Consistently high return on equity..."
  2. FCF positive 5+ years → "Strong free cash flow generation..."
  3. D/E = 0 (debt free) → "Debt-free balance sheet provides..."
  4. Revenue CAGR > 15% → "Revenue growing at above 15% CAGR..."
  5. OPM > 25% → "Operating profit margin above 25%..."
  6. PAT CAGR > 20% → "Net profit compounding at above 20%..."
  7. ICR > 10 or Debt Free → "Very high interest coverage ratio..."
  8. Dividend Yield > 2% + FCF > 0 → "Consistent dividend yield..."
  9. EPS CAGR > 15% → "Earnings per share growing above 15%..."
  10. ROE improving 3 years → "Return on equity improving..."
  11. Revenue < PAT CAGR (leverage) → "Revenue growing slower than profits..."
  12. Assets growing, debt declining → "Growing asset base funded by..."

CON RULES (12):
  1. D/E > 2.0 (non-financial) → "Debt-to-equity ratio of X is elevated..."
  2. FCF negative 3 years → "Free cash flow negative for 3 consecutive..."
  3. OPM declining 3 years → "Operating margins declining for 3..."
  4. Net profit negative → "Company reported a net loss..."
  5. Revenue declining 2+ years → "Revenue contraction over 2 consecutive..."
  6. ICR < 1.5 → "Interest coverage ratio below 1.5x..."
  7. Dividend payout > 100% → "Dividend payout ratio above 100%..."
  8. D/E rising 3 years → "Rising debt-to-equity ratio over 3 years..."
  9. EPS declining 3 years → "Earnings per share declining for 3..."
  10. ROCE < 10% → "Return on capital employed below 10%..."
  11. Net Debt > 3x EBITDA → "Net debt exceeding 3 times EBITDA..."
  12. Revenue CAGR < 5% → "Revenue growing at below 5% over 5 years..."

FEATURES:
  ✓ Confidence scoring (0-100%) based on signal strength
  ✓ Only includes rules with confidence > 60%
  ✓ Separate evaluator for each rule (eval_pro_rule_N, eval_con_rule_N)
  ✓ Verification that ALL 92 companies have ≥1 pro AND ≥1 con
  
OUTPUTS:
  - output/pros_cons_generated.csv (columns: company_id, type, rule_id, condition, text, confidence_pct)
  - output/pros_cons_verification.txt (coverage report)

KEY CLASSES:
  - Rule: Dataclass representing a single pro/con rule
  - ProsConsGenerator: Main engine with all 24 rule evaluators
  - generate_pros_cons_and_save(): Convenience function

USAGE:
  from src.nlp.pros_cons_generator import generate_pros_cons_and_save
  generate_pros_cons_and_save('financial_data.csv', 'output', total_companies=92)
"""

# ============================================================================
# DAY 31: CASH FLOW INTELLIGENCE MODULE
# ============================================================================

DAY_31_SUMMARY = """
OBJECTIVE: Classify companies by CFO quality, CapEx intensity, and capital allocation

METRICS:

  1. CFO QUALITY SCORE
     Formula: Average of (CFO / PAT) ratio over 5 years
     Labels:
       - High Quality: > 1.0 (CFO consistently exceeds profits)
       - Moderate: 0.5-1.0 (balanced cash conversion)
       - Accrual Risk: < 0.5 (low cash generation relative to profits)
  
  2. CAPEX INTENSITY
     Formula: abs(investing_activity) / sales × 100
     Labels:
       - Asset Light: < 3% (minimal capital requirements)
       - Moderate: 3-8% (normal capital expenditure)
       - Capital Intensive: > 8% (high capex demands)
  
  3. DISTRESS SIGNAL
     Condition: CFO < 0 AND CFF > 0
     Meaning: Burning cash from operations while raising financing
     → Automatic flag for review
  
  4. DELEVERAGING
     Condition: CFF < 0 AND borrowings declining YoY
     Meaning: Actively paying down debt from cash generation
     → Positive indicator of capital discipline
  
  5. CAPITAL ALLOCATION CLASSIFICATION
     Based on cash flow signs (CFO, CFI, CFF):
       - Shareholder Returns: CFO>0, CFI<0, CFF<0 (dividends/buybacks)
       - Debt Funded Investment: CFO>0, CFI<0, CFF>0 (borrowing to invest)
       - Growth Funded by Debt: CFO<0, CFI<0, CFF>0 (distress mode)
       - Cash Accumulation: CFO>0, CFI>0 (hoarding cash)
       - Asset Liquidation: CFO<0, CFI>0 (selling assets)
       - Distress: CFO<0, CFF>0, CFI<0 (critical signal)
       - Mixed: Other patterns

FEATURES:
  ✓ Automatic distress company flagging
  ✓ Deleveraging detection
  ✓ FCF CAGR calculation
  ✓ FCF-to-PAT conversion ratio
  ✓ Sector-level analysis

OUTPUTS:
  - output/cashflow_intelligence.xlsx (92 rows with all metrics)
  - output/distress_alerts.csv (flagged companies with CFO, CFF, net profit)

KEY CLASSES:
  - CashFlowIntelligence: Main analyzer with all metric calculations
  - analyze_cashflow_and_save(): Convenience function

USAGE:
  from src.analytics.cashflow_kpis import analyze_cashflow_and_save
  analyze_cashflow_and_save('financial_data.csv', 'output')
"""

# ============================================================================
# DAY 32: CAPITAL ALLOCATION REPORT
# ============================================================================

DAY_32_SUMMARY = """
OBJECTIVE: Verify and summarize capital allocation patterns

TASKS:
  1. Load capital_allocation.csv from Sprint 2
  2. Generate distribution summary for latest year (8 patterns × count)
  3. Add capital allocation column to cashflow_intelligence.xlsx
  4. Identify pattern changes year-over-year (e.g., Reinvestor → Distress)
  5. Save pattern_changes.csv with transitions

OUTPUT:
  - output/capital_allocation_summary.csv
  - output/pattern_changes.csv (company_id, year, from_pattern, to_pattern)

EXPECTED 8 PATTERNS:
  - Shareholder Returns
  - Debt Funded Investment
  - Growth Funded by Debt
  - Cash Accumulation
  - Asset Liquidation
  - Distress
  - Mixed
  - Pre-Revenue

KEY INSIGHT: Companies that shift from stable patterns to "Distress" or 
  "Growth Funded by Debt" in recent years are candidates for additional scrutiny.
"""

# ============================================================================
# DAYS 33-35: PDF TEARSHEET AND PORTFOLIO REPORTS
# ============================================================================

DAY_33_35_SUMMARY = """
OBJECTIVE: Generate 92 company tearsheets, 11 sector reports, and 1 portfolio summary

COMPANY TEARSHEET (2 pages):

  PAGE 1: Executive Summary
    - Navy header bar with company name and ticker
    - 6 KPI tiles (2×3 grid): ROE, ROCE, D/E, OPM, ICR, FCF
    - 10-year Revenue trend chart (bar)
    - 10-year Net Profit trend chart (bar)
    - ROE vs ROCE comparison chart (dual-axis line)
  
  PAGE 2: Detailed Analysis
    - Balance Sheet Composition (stacked bar by year)
      Equity | Borrowings | Other Liabilities
    - Cash Flow Waterfall (latest year)
      CFO → CFI → CFF → Net Change
    - Key Strengths (green bullets, max 5 items)
    - Key Concerns (red bullets, max 5 items)
    - Capital Allocation Badge (pattern label)

  TECHNICAL:
    ✓ All text uses WORDWRAP to prevent overflow
    ✓ Font scaling for readability
    ✓ Color scheme: Navy headers, light blue backgrounds, green/red accents
    ✓ Minimum file size: 30 KB (validation)
    ✓ ReportLab for pure Python PDF generation (no external tools)

SECTOR REPORTS (11 PDFs):

  Structure:
    - Sector summary page with:
      - Median KPIs (ROE, ROCE, OPM, D/E, ICR)
      - List of all companies in sector
      - 8 metrics per company (ticker, ROE, ROCE, OPM, D/E, ICR, EPS, Div Yield)

PORTFOLIO SUMMARY (1 PDF, multiple pages):

  Structure:
    - Alphabetical by ticker
    - One page per company
    - Each page shows:
      - Company name and sector
      - Top 6 KPIs with values
      - Trend indicators:
        ↑ UP if metric improved in latest year
        ↓ DOWN if metric declined
        → FLAT if within 2%

BATCH GENERATION:

  Features:
    ✓ Process all 92 companies sequentially
    ✓ Skip companies with < 3 years data
    ✓ Log skipped companies to output/skipped_tearsheets.csv
    ✓ Validate file sizes (>= 30 KB)
    ✓ Error handling with detailed logging
    ✓ Summary statistics at completion

KEY CLASSES:
  - CompanyTearsheet: Individual 2-page PDF generation
  - SectorReport: Sector summary PDF
  - BatchReportGenerator: Orchestrates all batch operations
    - generate_company_tearsheets()
    - generate_sector_reports()
    - generate_portfolio_summary()
    - generate_all_reports() [master function]

OUTPUTS:
  - reports/tearsheets/*.pdf (92 files, 2 pages each)
  - reports/sector/*.pdf (11 files)
  - reports/portfolio/portfolio_summary.pdf (N pages)
  - output/skipped_tearsheets.csv

USAGE:
  from src.reports.batch_generator import BatchReportGenerator
  import pandas as pd
  
  financial_df = pd.read_csv('financial_data.csv')
  pros_cons_df = pd.read_csv('output/pros_cons_generated.csv')
  
  generator = BatchReportGenerator('reports')
  summary = generator.generate_all_reports(financial_df, pros_cons_df)
"""

# ============================================================================
# INTEGRATION AND ORCHESTRATION
# ============================================================================

ORCHESTRATION = """
MAIN RUNNER: run_sprint5.py

Class: Sprint5Runner
  Methods:
    - run_day_29(analysis_file, computed_ratios_file)
    - run_day_30(financial_data_file)
    - run_day_31(financial_data_file)
    - run_day_32(capital_allocation_file)
    - run_day_33_34_35(financial_data_file, pros_cons_file)
    - run_all_days(config) ← Executes all days in sequence

Command-line Usage:
  # Run all days
  python run_sprint5.py --financial-file data.csv --analysis-file analysis.xlsx
  
  # Run specific day
  python run_sprint5.py --financial-file data.csv --day 30
  
  # Specify all inputs
  python run_sprint5.py \\
    --analysis-file analysis.xlsx \\
    --financial-file financial_data.csv \\
    --computed-ratios computed_ratios.csv \\
    --capital-allocation capital_allocation.csv \\
    --companies 92
"""

# ============================================================================
# DATA FLOW
# ============================================================================

DATA_FLOW = """
INPUT FILES:
  1. analysis.xlsx
     Columns: company_id, compounded_sales_growth, compounded_profit_growth, 
              stock_price_cagr, roe, ...
  
  2. financial_data.csv (or .xlsx)
     Columns: company_id, ticker, company_name, sector
     Financial metrics: ROE, ROCE, OPM, D/E, ICR, FCF, EPS, etc.
     Cash flow fields: cash_from_operations_cr, investing_activity, financing_activity, etc.
     Growth rates: revenue_cagr_5yr, pat_cagr_5yr, eps_cagr_5yr
  
  3. computed_ratios.csv (optional)
     From Ratio Engine for cross-validation
  
  4. capital_allocation.csv (from Sprint 2)
     Columns: company_id, year, cfo_sign, cfi_sign, cff_sign, pattern_label

PROCESSING FLOW:
  Day 29: analysis.xlsx → parse → analysis_parsed.csv
                              ↓
                        computed_ratios → cross-validate → cagr_validation.csv
  
  Day 30: financial_data.csv → evaluate 24 rules → pros_cons_generated.csv
  
  Day 31: financial_data.csv → analyze cash flows → cashflow_intelligence.xlsx
                                               → distress_alerts.csv
  
  Day 32: capital_allocation.csv → summarize → capital_allocation_summary.csv
  
  Days 33-35: financial_data.csv + pros_cons_generated.csv
                         ↓
              generate tearsheets → reports/tearsheets/*.pdf (92)
                         ↓
              generate sectors → reports/sector/*.pdf (11)
                         ↓
              generate portfolio → reports/portfolio/portfolio_summary.pdf

FINAL OUTPUTS (10 files):
  ✓ analysis_parsed.csv
  ✓ pros_cons_generated.csv
  ✓ cashflow_intelligence.xlsx
  ✓ distress_alerts.csv
  ✓ capital_allocation_summary.csv
  ✓ reports/tearsheets/ (92 PDFs)
  ✓ reports/sector/ (11 PDFs)
  ✓ reports/portfolio/portfolio_summary.pdf
  ✓ output/skipped_tearsheets.csv
  ✓ output/parse_failures.csv
"""

# ============================================================================
# EXIT CRITERIA (Definition of Done)
# ============================================================================

EXIT_CRITERIA = """
√ pros_cons_generated.csv has ≥1 pro and ≥1 con for every company (92 total)
√ All 92 tearsheets exist in reports/tearsheets/ and are ≥30 KB each
√ Visual review of 5 tearsheets (TCS, HDFCBANK, RELIANCE, SUNPHARMA, TATASTEEL)
  confirms no text overflow and no blank pages
√ cashflow_intelligence.xlsx has 92 rows with all required columns
√ output/distress_alerts.csv contains all flagged companies with complete data
√ output/capital_allocation_summary.csv shows distribution of 8 patterns
√ reports/sector/ directory contains 11 PDF files
√ reports/portfolio/portfolio_summary.pdf has one page per company in alphabetical order
√ output/skipped_tearsheets.csv logs any companies with insufficient data
√ All output CSVs and Excel files have correct column names and data types
√ Batch generation completes without unhandled exceptions
√ Logging shows completion status with counts and timing
√ Sprint 5 review meeting completed and signed off by team lead
"""

# ============================================================================
# TESTING CHECKLIST
# ============================================================================

TESTING_CHECKLIST = """
UNIT TESTING:

Day 29 - Parser:
  ✓ Test regex extraction on valid patterns
  ✓ Test edge cases: "10Years:21%", "10 year 21%", "10-year 21%"
  ✓ Test cross-validation logic with sample data
  ✓ Test failure logging

Day 30 - Pros/Cons:
  ✓ Test each pro rule with companies meeting criteria
  ✓ Test each con rule with companies meeting criteria
  ✓ Test confidence scoring
  ✓ Test verification that all companies have ≥1 pro and ≥1 con
  ✓ Test rule filtering (only include >60% confidence)

Day 31 - Cash Flow:
  ✓ Test CFO quality calculation
  ✓ Test CapEx intensity calculation
  ✓ Test distress signal detection
  ✓ Test deleveraging detection
  ✓ Test capital allocation classification

Days 33-35 - PDF Generation:
  ✓ Test tearsheet generation on 5 sample companies
  ✓ Verify PDF file size > 30 KB
  ✓ Visual inspection: no text overflow, all pages render
  ✓ Test sector report generation
  ✓ Test portfolio summary page count (= number of companies)
  ✓ Test batch generation with error handling
  ✓ Test skipped companies logging

INTEGRATION TESTING:

  ✓ Run complete pipeline with test dataset
  ✓ Verify all output files generated
  ✓ Cross-validate data consistency across files
  ✓ Test command-line interface with various argument combinations
  ✓ Test with real financial data (all 92 companies)
  ✓ Verify no memory leaks during batch processing

VISUAL INSPECTION:

  ✓ Open 5 random tearsheets and verify layout
  ✓ Check that KPI tiles display correctly
  ✓ Verify pros/cons text wraps properly
  ✓ Check that charts render (or placeholder displays)
  ✓ Inspect sector report formatting
  ✓ Review portfolio summary page ordering (alphabetical)
"""

# ============================================================================
# PERFORMANCE AND QUALITY STANDARDS
# ============================================================================

STANDARDS = """
PERFORMANCE:
  - Parser: Process 10K text fields in < 2 seconds
  - Pros/Cons: Evaluate 92 companies in < 30 seconds
  - Cash Flow: Analyze 92 companies in < 20 seconds
  - PDF Generation: Create all 92 tearsheets in < 5 minutes

QUALITY:
  - Zero unhandled exceptions in production run
  - 100% of 92 companies have ≥1 pro and ≥1 con
  - 100% of generated PDFs ≥30 KB and valid
  - All CSV files UTF-8 encoded with proper headers
  - All metrics rounded to 1-2 decimal places
  - All company data coverage > 95% (max 4 companies missing)

CODE QUALITY:
  - Modular design: Each day's tasks in separate module
  - Comprehensive logging with timestamps
  - Type hints on all function signatures
  - Docstrings on all classes and public methods
  - Graceful error handling with specific error messages
  - No hardcoded paths (all configurable)
  
DOCUMENTATION:
  - README.md with complete usage instructions
  - Inline code comments for complex logic
  - Docstrings explaining parameters and return values
  - Example usage in __main__ blocks
  - Requirements.txt with all dependencies
"""

print(PROJECT_STRUCTURE)
