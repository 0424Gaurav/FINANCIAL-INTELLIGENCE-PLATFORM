"""
Day 30: Auto Pros/Cons Generator
Implements 12 pro rules and 12 con rules for automatic analysis text generation
Each rule includes condition checking and confidence scoring
"""

import pandas as pd
from typing import List, Dict, Tuple, Optional
from pathlib import Path
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Rule:
    """Represents a pro or con rule"""
    rule_id: int
    rule_type: str  # 'pro' or 'con'
    condition_name: str
    text: str
    
    def __repr__(self):
        return f"Rule({self.rule_type}_{self.rule_id}: {self.condition_name})"


class ProsConsGenerator:
    """
    Generates pros and cons for companies based on financial metrics
    Implements 12 pro rules and 12 con rules with confidence scoring
    """
    
    # PRO RULES (1-12)
    PRO_RULES = [
        Rule(1, 'pro', 'High ROE', 
             "Consistently high return on equity above 20% demonstrates exceptional capital efficiency"),
        Rule(2, 'pro', 'Strong FCF History',
             "Strong free cash flow generation over 5 years signals healthy business fundamentals"),
        Rule(3, 'pro', 'Debt Free',
             "Debt-free balance sheet provides financial flexibility and eliminates interest burden"),
        Rule(4, 'pro', 'Revenue Growth',
             "Revenue growing at above 15% CAGR over 5 years reflects strong business momentum"),
        Rule(5, 'pro', 'High Operating Margin',
             "Operating profit margin above 25% indicates strong pricing power and cost discipline"),
        Rule(6, 'pro', 'Strong Profit Growth',
             "Net profit compounding at above 20% over 5 years creates significant shareholder value"),
        Rule(7, 'pro', 'Low Financial Stress',
             "Very high interest coverage ratio reflects negligible financial stress from debt servicing"),
        Rule(8, 'pro', 'Sustainable Dividend',
             "Consistent dividend yield above 2% backed by positive free cash flow"),
        Rule(9, 'pro', 'Strong EPS Growth',
             "Earnings per share growing above 15% CAGR indicates strong earnings quality and compounding"),
        Rule(10, 'pro', 'Improving ROE',
             "Return on equity improving for 3 consecutive years shows strengthening business quality"),
        Rule(11, 'pro', 'Operating Leverage',
             "Revenue growing slower than profits shows improving operating leverage and scale benefits"),
        Rule(12, 'pro', 'Self-Sustaining Growth',
             "Growing asset base funded by internal accruals reflects self-sustaining growth"),
    ]
    
    # CON RULES (1-12)
    CON_RULES = [
        Rule(1, 'con', 'High Leverage',
             "Debt-to-equity ratio of {value} is elevated for a non-financial company and warrants monitoring"),
        Rule(2, 'con', 'Negative FCF Trend',
             "Free cash flow negative for 3 consecutive years raises concern about cash generation quality"),
        Rule(3, 'con', 'Margin Pressure',
             "Operating margins declining for 3 consecutive years suggest pricing or cost pressure"),
        Rule(4, 'con', 'Unprofitable',
             "Company reported a net loss in the most recent financial year"),
        Rule(5, 'con', 'Revenue Decline',
             "Revenue contraction over 2 consecutive years indicates demand weakness or market share loss"),
        Rule(6, 'con', 'High Debt Service Risk',
             "Interest coverage ratio below 1.5x indicates the company is at risk of not meeting its debt obligations"),
        Rule(7, 'con', 'Unsustainable Dividend',
             "Dividend payout ratio above 100% means the company is paying dividends from reserves, which is unsustainable"),
        Rule(8, 'con', 'Rising Leverage',
             "Rising debt-to-equity ratio over 3 years suggests increasing financial leverage risk"),
        Rule(9, 'con', 'EPS Decline',
             "Earnings per share declining for 3 consecutive years reflects deteriorating profitability"),
        Rule(10, 'con', 'Low Returns on Capital',
             "Return on capital employed below 10% suggests the business is not generating sufficient returns on invested capital"),
        Rule(11, 'con', 'High Leverage Ratio',
             "Net debt exceeding 3 times EBITDA is a high leverage ratio and limits financial flexibility"),
        Rule(12, 'con', 'Weak Growth',
             "Revenue growing at below 5% over 5 years lags inflation and suggests limited business momentum"),
    ]
    
    def __init__(self):
        self.pros_output = []
        self.cons_output = []
    
    # ============ PRO RULE EVALUATORS ============
    
    def eval_pro_rule_1(self, row: Dict) -> Optional[float]:
        """Rule 1: ROE > 20% sustained for 3+ years"""
        try:
            # Check latest 3 years of ROE
            roe_cols = [col for col in row.keys() if 'return_on_equity_pct' in str(col)]
            if len(roe_cols) < 3:
                return None
            
            # Get last 3 years
            latest_roe_values = []
            for col in sorted(roe_cols)[-3:]:
                val = row.get(col)
                if pd.notna(val) and val > 20:
                    latest_roe_values.append(val)
            
            if len(latest_roe_values) >= 3:
                avg_roe = sum(latest_roe_values) / len(latest_roe_values)
                # Confidence based on how consistently it's above 20%
                confidence = min(95, 60 + (len(latest_roe_values) * 10))
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 1: {e}")
            return None
    
    def eval_pro_rule_2(self, row: Dict) -> Optional[float]:
        """Rule 2: FCF positive for 5+ consecutive years"""
        try:
            fcf_cols = [col for col in row.keys() if 'free_cash_flow' in str(col).lower()]
            if not fcf_cols:
                return None
            
            # Check if we have 5+ years of positive FCF
            positive_count = 0
            for col in sorted(fcf_cols)[-5:]:
                val = row.get(col)
                if pd.notna(val) and val > 0:
                    positive_count += 1
            
            if positive_count >= 5:
                return 85.0
            elif positive_count >= 3:
                return 70.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 2: {e}")
            return None
    
    def eval_pro_rule_3(self, row: Dict) -> Optional[float]:
        """Rule 3: D/E = 0 in latest year (debt free)"""
        try:
            de_cols = [col for col in row.keys() if 'debt_to_equity' in str(col).lower()]
            if not de_cols:
                return None
            
            latest_de = row.get(sorted(de_cols)[-1])
            if pd.notna(latest_de) and latest_de == 0:
                return 90.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 3: {e}")
            return None
    
    def eval_pro_rule_4(self, row: Dict) -> Optional[float]:
        """Rule 4: Revenue CAGR > 15% over 5 years"""
        try:
            rev_cagr = row.get('revenue_cagr_5yr')
            if pd.notna(rev_cagr) and rev_cagr > 15:
                confidence = min(90, 60 + (rev_cagr - 15) * 2)  # Scale with CAGR
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 4: {e}")
            return None
    
    def eval_pro_rule_5(self, row: Dict) -> Optional[float]:
        """Rule 5: OPM > 25% in latest year"""
        try:
            opm_cols = [col for col in row.keys() if 'operating_profit_margin' in str(col).lower()]
            if not opm_cols:
                return None
            
            latest_opm = row.get(sorted(opm_cols)[-1])
            if pd.notna(latest_opm) and latest_opm > 25:
                confidence = min(90, 60 + (latest_opm - 25))
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 5: {e}")
            return None
    
    def eval_pro_rule_6(self, row: Dict) -> Optional[float]:
        """Rule 6: PAT CAGR > 20% over 5 years"""
        try:
            pat_cagr = row.get('pat_cagr_5yr')
            if pd.notna(pat_cagr) and pat_cagr > 20:
                confidence = min(90, 60 + (pat_cagr - 20) * 2)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 6: {e}")
            return None
    
    def eval_pro_rule_7(self, row: Dict) -> Optional[float]:
        """Rule 7: ICR > 10 or Debt Free"""
        try:
            icr = row.get('interest_coverage')
            de = row.get('debt_to_equity')
            
            if pd.notna(icr) and icr > 10:
                return 85.0
            elif pd.notna(de) and de == 0:
                return 85.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 7: {e}")
            return None
    
    def eval_pro_rule_8(self, row: Dict) -> Optional[float]:
        """Rule 8: Dividend Yield > 2% with FCF positive"""
        try:
            div_yield = row.get('dividend_yield_pct')
            fcf = row.get('free_cash_flow_cr')
            
            if pd.notna(div_yield) and div_yield > 2 and pd.notna(fcf) and fcf > 0:
                return 80.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 8: {e}")
            return None
    
    def eval_pro_rule_9(self, row: Dict) -> Optional[float]:
        """Rule 9: EPS CAGR > 15% over 5 years"""
        try:
            eps_cagr = row.get('eps_cagr_5yr')
            if pd.notna(eps_cagr) and eps_cagr > 15:
                confidence = min(90, 60 + (eps_cagr - 15) * 2)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 9: {e}")
            return None
    
    def eval_pro_rule_10(self, row: Dict) -> Optional[float]:
        """Rule 10: ROE improving for 3 consecutive years"""
        try:
            roe_cols = sorted([col for col in row.keys() if 'return_on_equity_pct' in str(col)])
            if len(roe_cols) < 3:
                return None
            
            improving_count = 0
            for i in range(len(roe_cols) - 3, len(roe_cols) - 1):
                curr = row.get(roe_cols[i])
                next_val = row.get(roe_cols[i + 1])
                if pd.notna(curr) and pd.notna(next_val) and next_val > curr:
                    improving_count += 1
            
            if improving_count >= 3:
                return 80.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 10: {e}")
            return None
    
    def eval_pro_rule_11(self, row: Dict) -> Optional[float]:
        """Rule 11: Revenue CAGR > PAT CAGR (operating leverage)"""
        try:
            rev_cagr = row.get('revenue_cagr_5yr')
            pat_cagr = row.get('pat_cagr_5yr')
            
            if pd.notna(rev_cagr) and pd.notna(pat_cagr) and rev_cagr < pat_cagr:
                # Operating leverage = PAT growing faster than Revenue
                leverage = (pat_cagr - rev_cagr) / rev_cagr if rev_cagr != 0 else 0
                confidence = min(85, 60 + leverage * 10)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 11: {e}")
            return None
    
    def eval_pro_rule_12(self, row: Dict) -> Optional[float]:
        """Rule 12: Balance sheet assets growing with declining debt"""
        try:
            # Would need asset and debt columns for multiple years
            # This is a simplified check
            de_cols = sorted([col for col in row.keys() if 'debt_to_equity' in str(col).lower()])
            if len(de_cols) >= 2:
                latest_de = row.get(de_cols[-1])
                prev_de = row.get(de_cols[-2])
                if pd.notna(latest_de) and pd.notna(prev_de) and latest_de < prev_de:
                    return 75.0
            return None
        except Exception as e:
            logger.debug(f"Error in pro rule 12: {e}")
            return None
    
    # ============ CON RULE EVALUATORS ============
    
    def eval_con_rule_1(self, row: Dict) -> Optional[float]:
        """Rule 1: D/E > 2.0 for non-financial companies"""
        try:
            de = row.get('debt_to_equity')
            sector = row.get('sector', '').lower()
            
            # Skip if financial company
            if 'bank' in sector or 'financial' in sector or 'insurance' in sector:
                return None
            
            if pd.notna(de) and de > 2.0:
                confidence = min(90, 60 + (de - 2.0) * 5)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 1: {e}")
            return None
    
    def eval_con_rule_2(self, row: Dict) -> Optional[float]:
        """Rule 2: FCF negative for 3 consecutive years"""
        try:
            fcf_cols = sorted([col for col in row.keys() if 'free_cash_flow' in str(col).lower()])
            if len(fcf_cols) < 3:
                return None
            
            negative_count = 0
            for col in fcf_cols[-3:]:
                val = row.get(col)
                if pd.notna(val) and val < 0:
                    negative_count += 1
            
            if negative_count >= 3:
                return 85.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 2: {e}")
            return None
    
    def eval_con_rule_3(self, row: Dict) -> Optional[float]:
        """Rule 3: OPM declining for 3 consecutive years"""
        try:
            opm_cols = sorted([col for col in row.keys() if 'operating_profit_margin' in str(col).lower()])
            if len(opm_cols) < 3:
                return None
            
            declining_count = 0
            for i in range(len(opm_cols) - 3, len(opm_cols) - 1):
                curr = row.get(opm_cols[i])
                next_val = row.get(opm_cols[i + 1])
                if pd.notna(curr) and pd.notna(next_val) and next_val < curr:
                    declining_count += 1
            
            if declining_count >= 3:
                return 80.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 3: {e}")
            return None
    
    def eval_con_rule_4(self, row: Dict) -> Optional[float]:
        """Rule 4: Net profit negative in latest year"""
        try:
            np_cols = sorted([col for col in row.keys() if 'net_profit' in str(col).lower()])
            if not np_cols:
                return None
            
            latest_np = row.get(np_cols[-1])
            if pd.notna(latest_np) and latest_np < 0:
                return 90.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 4: {e}")
            return None
    
    def eval_con_rule_5(self, row: Dict) -> Optional[float]:
        """Rule 5: Revenue declining for 2+ years"""
        try:
            rev_cols = sorted([col for col in row.keys() if 'revenue' in str(col).lower() and 'cagr' not in str(col).lower()])
            if len(rev_cols) < 2:
                return None
            
            declining_count = 0
            for i in range(len(rev_cols) - 2, len(rev_cols) - 1):
                curr = row.get(rev_cols[i])
                next_val = row.get(rev_cols[i + 1])
                if pd.notna(curr) and pd.notna(next_val) and next_val < curr:
                    declining_count += 1
            
            if declining_count >= 2:
                return 85.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 5: {e}")
            return None
    
    def eval_con_rule_6(self, row: Dict) -> Optional[float]:
        """Rule 6: ICR < 1.5"""
        try:
            icr = row.get('interest_coverage')
            if pd.notna(icr) and icr < 1.5:
                confidence = min(90, 80 - (icr * 20))  # Higher risk as ICR approaches 0
                return max(65, confidence)
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 6: {e}")
            return None
    
    def eval_con_rule_7(self, row: Dict) -> Optional[float]:
        """Rule 7: Dividend payout > 100%"""
        try:
            div_payout = row.get('dividend_payout_ratio_pct')
            if pd.notna(div_payout) and div_payout > 100:
                confidence = min(90, 70 + (div_payout - 100) / 10)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 7: {e}")
            return None
    
    def eval_con_rule_8(self, row: Dict) -> Optional[float]:
        """Rule 8: D/E rising for 3 consecutive years"""
        try:
            de_cols = sorted([col for col in row.keys() if 'debt_to_equity' in str(col).lower()])
            if len(de_cols) < 3:
                return None
            
            rising_count = 0
            for i in range(len(de_cols) - 3, len(de_cols) - 1):
                curr = row.get(de_cols[i])
                next_val = row.get(de_cols[i + 1])
                if pd.notna(curr) and pd.notna(next_val) and next_val > curr:
                    rising_count += 1
            
            if rising_count >= 3:
                return 80.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 8: {e}")
            return None
    
    def eval_con_rule_9(self, row: Dict) -> Optional[float]:
        """Rule 9: EPS declining for 3 consecutive years"""
        try:
            eps_cols = sorted([col for col in row.keys() if 'earnings_per_share' in str(col).lower()])
            if len(eps_cols) < 3:
                return None
            
            declining_count = 0
            for i in range(len(eps_cols) - 3, len(eps_cols) - 1):
                curr = row.get(eps_cols[i])
                next_val = row.get(eps_cols[i + 1])
                if pd.notna(curr) and pd.notna(next_val) and next_val < curr:
                    declining_count += 1
            
            if declining_count >= 3:
                return 85.0
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 9: {e}")
            return None
    
    def eval_con_rule_10(self, row: Dict) -> Optional[float]:
        """Rule 10: ROCE < 10%"""
        try:
            roce = row.get('return_on_capital_employed_pct')
            if pd.notna(roce) and roce < 10:
                confidence = min(85, 70 - roce)  # Higher confidence as ROCE approaches 0
                return max(65, confidence)
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 10: {e}")
            return None
    
    def eval_con_rule_11(self, row: Dict) -> Optional[float]:
        """Rule 11: Net Debt > 3x EBITDA"""
        try:
            net_debt = row.get('net_debt')
            ebitda = row.get('ebitda')
            
            if pd.notna(net_debt) and pd.notna(ebitda) and ebitda > 0:
                ratio = net_debt / ebitda
                if ratio > 3:
                    confidence = min(90, 70 + (ratio - 3) * 5)
                    return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 11: {e}")
            return None
    
    def eval_con_rule_12(self, row: Dict) -> Optional[float]:
        """Rule 12: Revenue CAGR < 5% over 5 years"""
        try:
            rev_cagr = row.get('revenue_cagr_5yr')
            if pd.notna(rev_cagr) and rev_cagr < 5:
                confidence = max(65, 80 - (5 - rev_cagr) * 5)
                return confidence
            return None
        except Exception as e:
            logger.debug(f"Error in con rule 12: {e}")
            return None
    
    def evaluate_company(self, company_id: int, row: Dict) -> List[Dict]:
        """
        Evaluate all pros and cons for a company
        
        Args:
            company_id: Company ID
            row: Row of financial data
            
        Returns:
            List of generated pros and cons
        """
        results = []
        
        # Evaluate pro rules
        for rule in self.PRO_RULES:
            eval_method = getattr(self, f'eval_pro_rule_{rule.rule_id}')
            confidence = eval_method(row)
            if confidence and confidence > 60:  # Only include if confidence > 60%
                results.append({
                    'company_id': company_id,
                    'type': 'pro',
                    'rule_id': rule.rule_id,
                    'condition': rule.condition_name,
                    'text': rule.text,
                    'confidence_pct': round(confidence, 1)
                })
        
        # Evaluate con rules
        for rule in self.CON_RULES:
            eval_method = getattr(self, f'eval_con_rule_{rule.rule_id}')
            confidence = eval_method(row)
            if confidence and confidence > 60:  # Only include if confidence > 60%
                results.append({
                    'company_id': company_id,
                    'type': 'con',
                    'rule_id': rule.rule_id,
                    'condition': rule.condition_name,
                    'text': rule.text,
                    'confidence_pct': round(confidence, 1)
                })
        
        return results
    
    def generate_pros_cons(self, financial_data_df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate pros and cons for all companies
        
        Args:
            financial_data_df: DataFrame with financial metrics
            
        Returns:
            DataFrame with all generated pros and cons
        """
        all_results = []
        
        for idx, row in financial_data_df.iterrows():
            company_id = row.get('company_id') or idx
            company_results = self.evaluate_company(company_id, row.to_dict())
            all_results.extend(company_results)
        
        output_df = pd.DataFrame(all_results)
        if output_df.empty:
            output_df = pd.DataFrame(columns=['company_id', 'type', 'rule_id', 'condition', 'text', 'confidence_pct'])
        
        return output_df
    
    def verify_coverage(self, output_df: pd.DataFrame, total_companies: int) -> Dict:
        """
        Verify that all companies have at least 1 pro and 1 con
        
        Args:
            output_df: Generated pros/cons DataFrame
            total_companies: Total number of companies in database
            
        Returns:
            Verification report
        """
        if output_df.empty:
            return {'status': 'FAILED', 'message': 'No pros/cons generated'}
        
        companies_with_pro = output_df[output_df['type'] == 'pro']['company_id'].unique()
        companies_with_con = output_df[output_df['type'] == 'con']['company_id'].unique()
        
        companies_with_both = set(companies_with_pro) & set(companies_with_con)
        
        missing_pro = set(range(1, total_companies + 1)) - set(companies_with_pro)
        missing_con = set(range(1, total_companies + 1)) - set(companies_with_con)
        
        report = {
            'total_companies': total_companies,
            'companies_with_pro': len(companies_with_pro),
            'companies_with_con': len(companies_with_con),
            'companies_with_both': len(companies_with_both),
            'missing_pro': sorted(list(missing_pro)),
            'missing_con': sorted(list(missing_con)),
            'status': 'PASS' if len(companies_with_both) == total_companies else 'FAIL'
        }
        
        return report


def generate_pros_cons_and_save(financial_data_file: str, 
                               output_dir: str = 'output',
                               total_companies: int = 92) -> None:
    """
    Convenience function to generate pros/cons and save to CSV
    
    Args:
        financial_data_file: Path to financial data CSV/Excel
        output_dir: Output directory
        total_companies: Total number of companies
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Load data
    if financial_data_file.endswith('.csv'):
        df = pd.read_csv(financial_data_file)
    else:
        df = pd.read_excel(financial_data_file)
    
    logger.info(f"Loaded {len(df)} rows from {financial_data_file}")
    
    # Generate pros/cons
    generator = ProsConsGenerator()
    output_df = generator.generate_pros_cons(df)
    
    # Save output
    output_df.to_csv(output_path / 'pros_cons_generated.csv', index=False)
    logger.info(f"Saved {len(output_df)} pros/cons to {output_path / 'pros_cons_generated.csv'}")
    
    # Verify coverage
    report = generator.verify_coverage(output_df, total_companies)
    logger.info(f"Coverage verification: {report}")
    
    # Save verification report
    with open(output_path / 'pros_cons_verification.txt', 'w') as f:
        f.write("PROS/CONS COVERAGE VERIFICATION REPORT\n")
        f.write("=" * 50 + "\n")
        for key, value in report.items():
            f.write(f"{key}: {value}\n")
    
    logger.info(f"Verification report saved to {output_path / 'pros_cons_verification.txt'}")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        financial_file = sys.argv[1]
        generate_pros_cons_and_save(financial_file)
    else:
        print("Usage: python pros_cons_generator.py <financial_data.csv>")
