"""
Sprint 5 - Comprehensive NLP, Cash Flow Intelligence, and Report Generation System
Days 29-35 | Target: 70 Story Points | 92 Companies

This package contains complete implementations of:
  - Day 29: NLP Text Parser with regex extraction and CAGR cross-validation
  - Day 30: Pros/Cons Generator with 24 financial rules (12 pro + 12 con)
  - Day 31: Cash Flow Intelligence analyzer (CFO quality, CapEx, distress detection)
  - Days 33-35: PDF Report Generation (92 tearsheets, 11 sector reports, 1 portfolio summary)

Entry Points:
  from nlp.parser import parse_analysis_and_generate_outputs
  from nlp.pros_cons_generator import generate_pros_cons_and_save
  from analytics.cashflow_kpis import analyze_cashflow_and_save
  from reports.batch_generator import BatchReportGenerator

Main Orchestrator:
  from run_sprint5 import Sprint5Runner
  runner = Sprint5Runner()
  runner.run_all_days(config)
"""

__version__ = '1.0.0'
__author__ = 'Sprint 5 Development Team'
__all__ = [
    'nlp',
    'analytics', 
    'reports',
]
