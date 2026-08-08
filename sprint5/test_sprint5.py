"""
Sprint 5 Validation & Testing Script
Comprehensive check of all implementations
"""

import sys
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))


def test_imports():
    """Test that all modules can be imported"""
    logger.info("Testing module imports...")
    
    try:
        from nlp.parser import AnalysisTextParser, parse_analysis_and_generate_outputs
        logger.info("✓ nlp.parser imported")
    except Exception as e:
        logger.error(f"✗ nlp.parser failed: {e}")
        return False
    
    try:
        from nlp.pros_cons_generator import ProsConsGenerator, generate_pros_cons_and_save
        logger.info("✓ nlp.pros_cons_generator imported")
    except Exception as e:
        logger.error(f"✗ nlp.pros_cons_generator failed: {e}")
        return False
    
    try:
        from analytics.cashflow_kpis import CashFlowIntelligence, analyze_cashflow_and_save
        logger.info("✓ analytics.cashflow_kpis imported")
    except Exception as e:
        logger.error(f"✗ analytics.cashflow_kpis failed: {e}")
        return False
    
    try:
        from reports.tearsheet import CompanyTearsheet, generate_sample_tearsheets
        logger.info("✓ reports.tearsheet imported")
    except Exception as e:
        logger.error(f"✗ reports.tearsheet failed: {e}")
        return False
    
    try:
        from reports.sector_report import SectorReport, generate_sector_reports
        logger.info("✓ reports.sector_report imported")
    except Exception as e:
        logger.error(f"✗ reports.sector_report failed: {e}")
        return False
    
    try:
        from reports.batch_generator import BatchReportGenerator
        logger.info("✓ reports.batch_generator imported")
    except Exception as e:
        logger.error(f"✗ reports.batch_generator failed: {e}")
        return False
    
    return True


def test_parser():
    """Test Day 29 NLP Parser"""
    logger.info("\n" + "="*60)
    logger.info("Testing Day 29: NLP Parser")
    logger.info("="*60)
    
    try:
        from nlp.parser import AnalysisTextParser
        
        parser = AnalysisTextParser()
        
        # Test regex extraction
        test_cases = [
            ("10 Years: 21.0%", (10, 21.0)),
            ("10Years:21%", (10, 21.0)),
            ("5 year 15.5%", (5, 15.5)),
            ("no match here", None),
        ]
        
        for text, expected in test_cases:
            result = parser.parse_text_field(text, "test")
            if expected is None:
                assert result is None, f"Expected None for '{text}', got {result}"
            else:
                assert result == expected, f"Expected {expected} for '{text}', got {result}"
                logger.info(f"✓ Parsed: '{text}' → {result}")
        
        return True
    except Exception as e:
        logger.error(f"✗ Parser test failed: {e}")
        return False


def test_pros_cons():
    """Test Day 30 Pros/Cons Generator"""
    logger.info("\n" + "="*60)
    logger.info("Testing Day 30: Pros/Cons Generator")
    logger.info("="*60)
    
    try:
        from nlp.pros_cons_generator import ProsConsGenerator
        
        generator = ProsConsGenerator()
        
        # Test with sample company data
        company_data = {
            'company_id': 1,
            'return_on_equity_pct': 25.0,
            'revenue_cagr_5yr': 20.0,
            'debt_to_equity': 0.5,
            'interest_coverage': 15.0,
            'free_cash_flow_cr': 1000,
            'operating_profit_margin_pct': 30.0,
            'pat_cagr_5yr': 22.0,
            'earnings_per_share': 50.0,
            'eps_cagr_5yr': 18.0,
        }
        
        results = generator.evaluate_company(1, company_data)
        
        logger.info(f"✓ Generated {len(results)} pros/cons for sample company")
        logger.info(f"  Pros: {sum(1 for r in results if r['type']=='pro')}")
        logger.info(f"  Cons: {sum(1 for r in results if r['type']=='con')}")
        
        # Verify at least some rules fired
        assert len(results) > 0, "No rules triggered for high-quality company"
        
        return True
    except Exception as e:
        logger.error(f"✗ Pros/Cons test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cashflow():
    """Test Day 31 Cash Flow Intelligence"""
    logger.info("\n" + "="*60)
    logger.info("Testing Day 31: Cash Flow Intelligence")
    logger.info("="*60)
    
    try:
        from analytics.cashflow_kpis import CashFlowIntelligence
        
        analyzer = CashFlowIntelligence()
        
        # Test CFO quality calculation
        cfo_values = [100, 110, 105, 115, 120]
        pat_values = [90, 100, 95, 105, 110]
        
        score, label = analyzer.calculate_cfo_quality(cfo_values, pat_values)
        logger.info(f"✓ CFO Quality: {score} ({label})")
        assert label in ['High Quality', 'Moderate', 'Accrual Risk']
        
        # Test CapEx intensity
        capex_intensity, capex_label = analyzer.calculate_capex_intensity(500, 10000)
        logger.info(f"✓ CapEx Intensity: {capex_intensity}% ({capex_label})")
        assert capex_label in ['Asset Light', 'Moderate', 'Capital Intensive']
        
        # Test distress signal
        distress = analyzer.check_distress_signal(-100, 500)
        logger.info(f"✓ Distress Signal Detection: {distress}")
        assert distress == True
        
        return True
    except Exception as e:
        logger.error(f"✗ Cash Flow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_tearsheet():
    """Test Days 33-35 Tearsheet Generation"""
    logger.info("\n" + "="*60)
    logger.info("Testing Days 33-35: Tearsheet Generation")
    logger.info("="*60)
    
    try:
        from reports.tearsheet import CompanyTearsheet
        from pathlib import Path
        
        # Create sample tearsheet
        tearsheet = CompanyTearsheet(1, 'Test Company', 'TEST')
        
        sample_data = {
            'return_on_equity_pct': 22.5,
            'return_on_capital_employed_pct': 18.3,
            'debt_to_equity': 0.15,
            'operating_profit_margin_pct': 21.0,
            'interest_coverage': 45.2,
            'free_cash_flow_cr': 8500,
            'capital_allocation_label': 'Shareholder Returns'
        }
        
        tearsheet.load_company_data(sample_data)
        tearsheet.load_pros_cons(
            ['Pro 1', 'Pro 2', 'Pro 3'],
            ['Con 1', 'Con 2', 'Con 3']
        )
        
        # Test PDF generation
        output_file = Path('output/test_tearsheet.pdf')
        output_file.parent.mkdir(exist_ok=True)
        
        result = tearsheet.generate(output_file)
        
        if result and output_file.exists():
            file_size = output_file.stat().st_size
            logger.info(f"✓ Generated tearsheet: {file_size} bytes")
            
            # Verify file size
            assert file_size > 10000, f"File too small: {file_size} bytes"
            
            # Cleanup
            output_file.unlink()
            
            return True
        else:
            logger.error("✗ Failed to generate tearsheet")
            return False
    
    except Exception as e:
        logger.error(f"✗ Tearsheet test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_directory_structure():
    """Verify all required directories exist"""
    logger.info("\n" + "="*60)
    logger.info("Testing Directory Structure")
    logger.info("="*60)
    
    required_dirs = [
        'src/nlp',
        'src/analytics',
        'src/reports',
        'output',
        'reports/tearsheets',
        'reports/sector',
        'reports/portfolio',
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        full_path = Path(dir_path)
        if full_path.exists():
            logger.info(f"✓ {dir_path}/")
        else:
            logger.error(f"✗ {dir_path}/ missing")
            all_exist = False
    
    return all_exist


def test_file_existence():
    """Verify all required source files exist"""
    logger.info("\n" + "="*60)
    logger.info("Testing File Existence")
    logger.info("="*60)
    
    required_files = [
        'src/nlp/__init__.py',
        'src/nlp/parser.py',
        'src/nlp/pros_cons_generator.py',
        'src/analytics/__init__.py',
        'src/analytics/cashflow_kpis.py',
        'src/reports/__init__.py',
        'src/reports/tearsheet.py',
        'src/reports/sector_report.py',
        'src/reports/batch_generator.py',
        'run_sprint5.py',
        'requirements.txt',
        'README.md',
        'IMPLEMENTATION_SUMMARY.md',
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = Path(file_path)
        if full_path.exists():
            logger.info(f"✓ {file_path}")
        else:
            logger.error(f"✗ {file_path} missing")
            all_exist = False
    
    return all_exist


def run_all_tests():
    """Run all validation tests"""
    logger.info("\n" + "="*60)
    logger.info("SPRINT 5 VALIDATION TEST SUITE")
    logger.info("="*60)
    
    tests = [
        ("Directory Structure", test_directory_structure),
        ("File Existence", test_file_existence),
        ("Module Imports", test_imports),
        ("Day 29: Parser", test_parser),
        ("Day 30: Pros/Cons", test_pros_cons),
        ("Day 31: Cash Flow", test_cashflow),
        ("Days 33-35: Tearsheet", test_tearsheet),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            logger.error(f"✗ {test_name} crashed: {e}")
            results[test_name] = False
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("TEST SUMMARY")
    logger.info("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status} - {test_name}")
    
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✓✓✓ ALL TESTS PASSED ✓✓✓")
        return True
    else:
        logger.info(f"\n✗✗✗ {total - passed} TESTS FAILED ✗✗✗")
        return False


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
