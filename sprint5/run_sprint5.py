"""
Sprint 5 Main Runner
Orchestrates all tasks for Days 29-35
"""

import sys
from pathlib import Path
import logging
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from nlp.parser import parse_analysis_and_generate_outputs
from nlp.pros_cons_generator import generate_pros_cons_and_save
from analytics.cashflow_kpis import analyze_cashflow_and_save
from reports.batch_generator import BatchReportGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Sprint5Runner:
    """
    Main orchestrator for Sprint 5 execution (Days 29-35)
    """
    
    def __init__(self):
        self.output_dir = Path('output')
        self.output_dir.mkdir(exist_ok=True)
        self.start_time = datetime.now()
    
    def run_day_29(self, analysis_file: str, computed_ratios_file: str = None):
        """
        Day 29: NLP Analysis Text Parser
        Parse text fields and cross-validate CAGR values
        """
        logger.info("\n" + "="*60)
        logger.info("DAY 29 - NLP ANALYSIS TEXT PARSER")
        logger.info("="*60)
        
        try:
            parse_analysis_and_generate_outputs(
                analysis_file,
                computed_ratios_file,
                str(self.output_dir)
            )
            logger.info("✓ Day 29 complete")
            return True
        except Exception as e:
            logger.error(f"✗ Day 29 failed: {e}")
            return False
    
    def run_day_30(self, financial_data_file: str, total_companies: int = 92):
        """
        Day 30: Auto Pros/Cons Generator
        Generate pros and cons for all companies with confidence scoring
        """
        logger.info("\n" + "="*60)
        logger.info("DAY 30 - AUTO PROS/CONS GENERATOR")
        logger.info("="*60)
        
        try:
            generate_pros_cons_and_save(
                financial_data_file,
                str(self.output_dir),
                total_companies
            )
            logger.info("✓ Day 30 complete")
            return True
        except Exception as e:
            logger.error(f"✗ Day 30 failed: {e}")
            return False
    
    def run_day_31(self, financial_data_file: str):
        """
        Day 31: Cash Flow Intelligence Module
        Analyze CFO quality, CapEx intensity, distress signals
        """
        logger.info("\n" + "="*60)
        logger.info("DAY 31 - CASH FLOW INTELLIGENCE MODULE")
        logger.info("="*60)
        
        try:
            analyze_cashflow_and_save(
                financial_data_file,
                str(self.output_dir)
            )
            logger.info("✓ Day 31 complete")
            return True
        except Exception as e:
            logger.error(f"✗ Day 31 failed: {e}")
            return False
    
    def run_day_32(self, capital_allocation_file: str = None):
        """
        Day 32: Capital Allocation Report
        Verify and summarize capital allocation patterns
        """
        logger.info("\n" + "="*60)
        logger.info("DAY 32 - CAPITAL ALLOCATION REPORT")
        logger.info("="*60)
        
        try:
            import pandas as pd
            
            # Load capital allocation data
            if capital_allocation_file:
                ca_df = pd.read_csv(capital_allocation_file)
                
                # Generate distribution summary for latest year
                logger.info("Capital Allocation Pattern Distribution (Latest Year):")
                pattern_dist = ca_df[ca_df['year'] == ca_df['year'].max()]['pattern_label'].value_counts()
                for pattern, count in pattern_dist.items():
                    logger.info(f"  {pattern}: {count} companies")
                
                # Save distribution summary
                summary_file = self.output_dir / 'capital_allocation_summary.csv'
                pattern_dist.to_csv(summary_file)
                logger.info(f"✓ Saved summary to {summary_file}")
            
            logger.info("✓ Day 32 complete")
            return True
        except Exception as e:
            logger.error(f"✗ Day 32 failed: {e}")
            return False
    
    def run_day_33_34_35(self, financial_data_file: str, 
                        pros_cons_file: str = None):
        """
        Days 33-35: PDF Tearsheet and Portfolio Reports
        Generate company tearsheets, sector reports, and portfolio summary
        """
        logger.info("\n" + "="*60)
        logger.info("DAYS 33-35 - PDF REPORT GENERATION")
        logger.info("="*60)
        
        try:
            import pandas as pd
            
            # Load financial data
            if financial_data_file.endswith('.csv'):
                financial_df = pd.read_csv(financial_data_file)
            else:
                financial_df = pd.read_excel(financial_data_file)
            
            logger.info(f"Loaded {len(financial_df)} companies")
            
            # Load pros/cons if available
            pros_cons_df = None
            if pros_cons_file:
                pros_cons_df = pd.read_csv(pros_cons_file)
                logger.info(f"Loaded pros/cons for {pros_cons_df['company_id'].nunique()} companies")
            
            # Generate reports
            generator = BatchReportGenerator(output_dir='reports')
            summary = generator.generate_all_reports(financial_df, pros_cons_df)
            
            logger.info("✓ Days 33-35 complete")
            return True
        except Exception as e:
            logger.error(f"✗ Days 33-35 failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_all_days(self, config: dict):
        """
        Execute all days in sequence
        
        Args:
            config: Configuration dictionary with file paths
        """
        logger.info("SPRINT 5 - COMPREHENSIVE EXECUTION")
        logger.info(f"Start time: {self.start_time}")
        
        results = {
            'day_29': self.run_day_29(config.get('analysis_file'), config.get('computed_ratios_file')),
            'day_30': self.run_day_30(config.get('financial_data_file'), config.get('total_companies', 92)),
            'day_31': self.run_day_31(config.get('financial_data_file')),
            'day_32': self.run_day_32(config.get('capital_allocation_file')),
            'day_33_35': self.run_day_33_34_35(
                config.get('financial_data_file'),
                config.get('pros_cons_file', str(self.output_dir / 'pros_cons_generated.csv'))
            )
        }
        
        # Summary
        logger.info("\n" + "="*60)
        logger.info("SPRINT 5 EXECUTION SUMMARY")
        logger.info("="*60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for day, result in results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            logger.info(f"{day}: {status}")
        
        logger.info(f"\nTotal: {passed}/{total} tasks passed")
        
        end_time = datetime.now()
        duration = end_time - self.start_time
        logger.info(f"End time: {end_time}")
        logger.info(f"Duration: {duration}")
        
        return passed == total


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Sprint 5 Runner - Days 29-35')
    parser.add_argument('--analysis-file', help='Path to analysis.xlsx')
    parser.add_argument('--financial-file', help='Path to financial data CSV')
    parser.add_argument('--computed-ratios', help='Path to computed ratios CSV')
    parser.add_argument('--capital-allocation', help='Path to capital allocation CSV')
    parser.add_argument('--companies', type=int, default=92, help='Total number of companies')
    parser.add_argument('--day', type=int, help='Run specific day (29-35)')
    
    args = parser.parse_args()
    
    runner = Sprint5Runner()
    
    config = {
        'analysis_file': args.analysis_file,
        'financial_data_file': args.financial_file,
        'computed_ratios_file': args.computed_ratios,
        'capital_allocation_file': args.capital_allocation,
        'total_companies': args.companies
    }
    
    if args.day:
        if args.day == 29:
            runner.run_day_29(config['analysis_file'], config['computed_ratios_file'])
        elif args.day == 30:
            runner.run_day_30(config['financial_data_file'])
        elif args.day == 31:
            runner.run_day_31(config['financial_data_file'])
        elif args.day == 32:
            runner.run_day_32(config['capital_allocation_file'])
        elif args.day in [33, 34, 35]:
            runner.run_day_33_34_35(config['financial_data_file'])
    else:
        runner.run_all_days(config)


if __name__ == '__main__':
    main()
