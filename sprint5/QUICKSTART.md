"""
Quick Start Guide for Sprint 5
"""

# INSTALLATION
pip install -r requirements.txt

# BASIC USAGE

# 1. Parse analysis text (Day 29)
python -c "
from src.nlp.parser import parse_analysis_and_generate_outputs
parse_analysis_and_generate_outputs('data/analysis.xlsx', 'data/computed_ratios.csv', 'output')
"

# 2. Generate pros/cons (Day 30)
python -c "
from src.nlp.pros_cons_generator import generate_pros_cons_and_save
generate_pros_cons_and_save('data/financial_data.csv', 'output')
"

# 3. Analyze cash flow (Day 31)
python -c "
from src.analytics.cashflow_kpis import analyze_cashflow_and_save
analyze_cashflow_and_save('data/financial_data.csv', 'output')
"

# 4. Generate all reports (Days 33-35)
python -c "
import pandas as pd
from src.reports.batch_generator import BatchReportGenerator

df = pd.read_csv('data/financial_data.csv')
pros_cons = pd.read_csv('output/pros_cons_generated.csv')

generator = BatchReportGenerator('reports')
summary = generator.generate_all_reports(df, pros_cons)
print(summary)
"

# RUN ALL DAYS
python run_sprint5.py \\
  --financial-file data/financial_data.csv \\
  --analysis-file data/analysis.xlsx \\
  --computed-ratios data/computed_ratios.csv \\
  --capital-allocation data/capital_allocation.csv

# CHECK RESULTS
ls -lh output/*.csv
ls -lh output/*.xlsx
ls -lh reports/tearsheets/ | wc -l    # Should be 92
ls -lh reports/sector/ | wc -l        # Should be 11
ls -lh reports/portfolio/

# VERIFY COVERAGE
python -c "
import pandas as pd
df = pd.read_csv('output/pros_cons_generated.csv')
print('Companies with pros:', df[df['type']=='pro']['company_id'].nunique())
print('Companies with cons:', df[df['type']=='con']['company_id'].nunique())
"
