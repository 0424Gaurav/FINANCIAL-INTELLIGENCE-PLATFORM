"""
Day 31: Cash Flow Intelligence Module
Analyzes cash flow quality, CapEx intensity, distress signals, and deleveraging flags
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CashFlowIntelligence:
    """
    Analyzes cash flow metrics to assess:
    - CFO Quality (Operating Cash Flow to Net Profit ratio)
    - CapEx Intensity (Capital expenditure as % of sales)
    - Distress Signals (burning cash while raising financing)
    - Deleveraging (paying down debt)
    - Capital Allocation Patterns
    """
    
    def __init__(self):
        self.intelligence_data = []
        self.distress_alerts = []
    
    def calculate_cfo_quality(self, cfo_values: list, pat_values: list) -> Tuple[float, str]:
        """
        Calculate CFO Quality Score: CFO/PAT ratio averaged over available years
        
        Args:
            cfo_values: List of cash from operations values (5 years)
            pat_values: List of net profit (PAT) values (5 years)
            
        Returns:
            Tuple of (avg_ratio, quality_label)
        """
        ratios = []
        
        for cfo, pat in zip(cfo_values, pat_values):
            if pd.notna(cfo) and pd.notna(pat) and pat != 0:
                ratio = cfo / pat
                ratios.append(ratio)
        
        if not ratios:
            return None, 'Unknown'
        
        avg_ratio = np.mean(ratios)
        
        # Label based on quality
        if avg_ratio > 1.0:
            label = 'High Quality'
        elif avg_ratio >= 0.5:
            label = 'Moderate'
        else:
            label = 'Accrual Risk'
        
        return round(avg_ratio, 3), label
    
    def calculate_capex_intensity(self, investing_activity: float, sales: float) -> Tuple[float, str]:
        """
        Calculate CapEx Intensity: abs(investing_activity) / sales x 100
        
        Args:
            investing_activity: Net cash flow from investing (negative for outflows)
            sales: Revenue/Sales
            
        Returns:
            Tuple of (capex_intensity_pct, intensity_label)
        """
        if pd.isna(investing_activity) or pd.isna(sales) or sales == 0:
            return None, 'Unknown'
        
        capex_intensity = (abs(investing_activity) / sales) * 100
        
        # Label based on intensity
        if capex_intensity < 3:
            label = 'Asset Light'
        elif capex_intensity <= 8:
            label = 'Moderate'
        else:
            label = 'Capital Intensive'
        
        return round(capex_intensity, 2), label
    
    def calculate_fcf_cagr(self, fcf_values: list) -> Optional[float]:
        """
        Calculate Free Cash Flow CAGR over available years
        
        Args:
            fcf_values: List of FCF values
            
        Returns:
            CAGR percentage or None
        """
        valid_fcf = [f for f in fcf_values if pd.notna(f)]
        
        if len(valid_fcf) < 2 or valid_fcf[0] <= 0:
            return None
        
        years = len(valid_fcf) - 1
        if years == 0:
            return None
        
        try:
            cagr = (((valid_fcf[-1] / valid_fcf[0]) ** (1 / years)) - 1) * 100
            return round(cagr, 2)
        except:
            return None
    
    def calculate_fcf_conversion(self, total_fcf: float, total_pat: float) -> Optional[float]:
        """
        Calculate FCF to PAT conversion ratio over 5 years
        
        Args:
            total_fcf: Sum of FCF over 5 years
            total_pat: Sum of PAT over 5 years
            
        Returns:
            Conversion percentage or None
        """
        if pd.isna(total_fcf) or pd.isna(total_pat) or total_pat == 0:
            return None
        
        conversion = (total_fcf / total_pat) * 100
        return round(conversion, 2)
    
    def check_distress_signal(self, cfo_latest: float, cff_latest: float) -> bool:
        """
        Detect distress signal: CFO < 0 AND CFF > 0
        (Burning cash from operations while raising financing)
        
        Args:
            cfo_latest: Latest year CFO value
            cff_latest: Latest year CFF value
            
        Returns:
            True if distress signal detected
        """
        if pd.isna(cfo_latest) or pd.isna(cff_latest):
            return False
        
        return cfo_latest < 0 and cff_latest > 0
    
    def check_deleveraging(self, cff_latest: float, 
                          borrowings_latest: float, 
                          borrowings_prev: float) -> bool:
        """
        Detect deleveraging flag: CFF < 0 AND borrowings declining YoY
        
        Args:
            cff_latest: Latest year CFF value
            borrowings_latest: Latest year total borrowings
            borrowings_prev: Previous year total borrowings
            
        Returns:
            True if deleveraging detected
        """
        if pd.isna(cff_latest) or pd.isna(borrowings_latest) or pd.isna(borrowings_prev):
            return False
        
        return cff_latest < 0 and borrowings_latest < borrowings_prev
    
    def classify_capital_allocation(self, cfo: float, cfi: float, cff: float, 
                                   retained_earnings: float = None) -> str:
        """
        Classify capital allocation pattern from cash flow signs
        
        Args:
            cfo: Cash from operations
            cfi: Cash from investing
            cff: Cash from financing
            retained_earnings: Optional retained earnings change
            
        Returns:
            Capital allocation pattern label
        """
        # Standard classification based on cash flow signs
        if cfo > 0 and cfi < 0 and cff < 0:
            return 'Shareholder Returns'
        elif cfo > 0 and cfi < 0 and cff > 0:
            return 'Debt Funded Investment'
        elif cfo < 0 and cfi < 0 and cff > 0:
            return 'Growth Funded by Debt'
        elif cfo > 0 and cfi > 0:
            return 'Cash Accumulation'
        elif cfo < 0 and cfi > 0:
            return 'Asset Liquidation'
        elif cfo < 0 and cfi < 0 and cff > 0:
            return 'Distress'
        else:
            return 'Mixed'
    
    def analyze_company(self, company_data: Dict, 
                       years_available: int = 5) -> Optional[Dict]:
        """
        Comprehensive cash flow analysis for a single company
        
        Args:
            company_data: Dictionary with company metrics
            years_available: Number of years of data available
            
        Returns:
            Dictionary with analysis results or None
        """
        try:
            company_id = company_data.get('company_id')
            sector = company_data.get('sector', 'Unknown')
            
            # Extract CFO and PAT arrays (assuming columns: cfo_y0, cfo_y1, ..., pat_y0, pat_y1, ...)
            cfo_values = []
            pat_values = []
            fcf_values = []
            cfi_values = []
            cff_values = []
            borrowing_values = []
            sales_values = []
            
            for i in range(years_available):
                cfo = company_data.get(f'cfo_y{i}') or company_data.get('cash_from_operations_cr')
                pat = company_data.get(f'pat_y{i}') or company_data.get('net_profit')
                fcf = company_data.get(f'fcf_y{i}') or company_data.get('free_cash_flow_cr')
                cfi = company_data.get(f'cfi_y{i}')
                cff = company_data.get(f'cff_y{i}')
                borrowing = company_data.get(f'borrowing_y{i}') or company_data.get('total_debt_cr')
                sales = company_data.get(f'sales_y{i}') or company_data.get('revenue')
                
                if pd.notna(cfo):
                    cfo_values.append(cfo)
                if pd.notna(pat):
                    pat_values.append(pat)
                if pd.notna(fcf):
                    fcf_values.append(fcf)
                if pd.notna(cfi):
                    cfi_values.append(cfi)
                if pd.notna(cff):
                    cff_values.append(cff)
                if pd.notna(borrowing):
                    borrowing_values.append(borrowing)
                if pd.notna(sales):
                    sales_values.append(sales)
            
            # Calculate metrics
            cfo_quality_score, cfo_quality_label = self.calculate_cfo_quality(cfo_values, pat_values)
            
            capex_intensity_pct, capex_label = self.calculate_capex_intensity(
                cfi_values[-1] if cfi_values else None,
                sales_values[-1] if sales_values else None
            )
            
            fcf_cagr = self.calculate_fcf_cagr(fcf_values)
            fcf_conversion = self.calculate_fcf_conversion(sum(fcf_values), sum(pat_values))
            
            # Check flags
            distress_flag = self.check_distress_signal(
                cfo_values[-1] if cfo_values else None,
                cff_values[-1] if cff_values else None
            )
            
            deleveraging_flag = self.check_deleveraging(
                cff_values[-1] if cff_values else None,
                borrowing_values[-1] if borrowing_values else None,
                borrowing_values[-2] if len(borrowing_values) > 1 else None
            )
            
            # Determine capital allocation
            capital_allocation_label = self.classify_capital_allocation(
                cfo_values[-1] if cfo_values else 0,
                cfi_values[-1] if cfi_values else 0,
                cff_values[-1] if cff_values else 0
            )
            
            result = {
                'company_id': company_id,
                'sector': sector,
                'cfo_quality_score': cfo_quality_score,
                'cfo_quality_label': cfo_quality_label,
                'capex_intensity_pct': capex_intensity_pct,
                'capex_label': capex_label,
                'fcf_cagr_5yr': fcf_cagr,
                'fcf_conversion_pct': fcf_conversion,
                'distress_flag': 'YES' if distress_flag else 'NO',
                'deleveraging_flag': 'YES' if deleveraging_flag else 'NO',
                'capital_allocation_label': capital_allocation_label
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing company {company_data.get('company_id')}: {e}")
            return None
    
    def analyze_portfolio(self, financial_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Analyze cash flow intelligence for entire portfolio
        
        Args:
            financial_df: DataFrame with financial data for all companies
            
        Returns:
            Tuple of (intelligence_df, distress_alerts_df)
        """
        all_analysis = []
        distress_companies = []
        
        for idx, row in financial_df.iterrows():
            result = self.analyze_company(row.to_dict())
            if result:
                all_analysis.append(result)
                
                # Collect distress signals
                if result['distress_flag'] == 'YES':
                    distress_companies.append({
                        'company_id': result['company_id'],
                        'sector': result['sector'],
                        'cfo_quality_label': result['cfo_quality_label'],
                        'distress_flag': 'YES',
                        'capital_allocation': result['capital_allocation_label'],
                        'cfo_quality_score': result['cfo_quality_score'],
                        'capex_intensity_pct': result['capex_intensity_pct']
                    })
        
        intelligence_df = pd.DataFrame(all_analysis)
        distress_df = pd.DataFrame(distress_companies)
        
        logger.info(f"Analyzed {len(intelligence_df)} companies")
        logger.info(f"Identified {len(distress_df)} companies with distress signals")
        
        return intelligence_df, distress_df


def analyze_cashflow_and_save(financial_data_file: str, 
                             output_dir: str = 'output') -> None:
    """
    Convenience function to analyze cash flow and generate outputs
    
    Args:
        financial_data_file: Path to financial data CSV/Excel
        output_dir: Output directory
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Load data
    if financial_data_file.endswith('.csv'):
        df = pd.read_csv(financial_data_file)
    else:
        df = pd.read_excel(financial_data_file)
    
    logger.info(f"Loaded {len(df)} rows from {financial_data_file}")
    
    # Analyze
    analyzer = CashFlowIntelligence()
    intelligence_df, distress_df = analyzer.analyze_portfolio(df)
    
    # Save outputs
    intelligence_df.to_excel(output_path / 'cashflow_intelligence.xlsx', index=False)
    logger.info(f"Saved cash flow intelligence to {output_path / 'cashflow_intelligence.xlsx'}")
    
    distress_df.to_csv(output_path / 'distress_alerts.csv', index=False)
    logger.info(f"Saved {len(distress_df)} distress alerts to {output_path / 'distress_alerts.csv'}")
    
    # Summary stats
    logger.info(f"\nCash Flow Quality Distribution:")
    logger.info(intelligence_df['cfo_quality_label'].value_counts())
    
    logger.info(f"\nCapEx Intensity Distribution:")
    logger.info(intelligence_df['capex_label'].value_counts())
    
    logger.info(f"\nCapital Allocation Distribution:")
    logger.info(intelligence_df['capital_allocation_label'].value_counts())


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        financial_file = sys.argv[1]
        analyze_cashflow_and_save(financial_file)
    else:
        print("Usage: python cashflow_kpis.py <financial_data.csv>")
