"""
Day 29: NLP Analysis Text Parser
Parses text fields from analysis.xlsx using regex to extract CAGR and growth metrics
Regex Pattern: (\d+)\s*Years?:?\s*([\d.]+)% extracts period (e.g., 10) and value (e.g., 21.0)
"""

import re
import pandas as pd
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnalysisTextParser:
    """
    Parses text fields containing CAGR and growth metrics from analysis.xlsx
    Target fields: compounded_sales_growth, compounded_profit_growth, stock_price_cagr, roe
    """
    
    # Regex pattern to extract period and value
    # Matches patterns like: "10 Years: 21%", "10Years:21%", "10 year 21%", etc.
    PATTERN = re.compile(r'(\d+)\s*Years?:?\s*([\d.]+)\s*%', re.IGNORECASE)
    
    def __init__(self):
        self.parsed_data = []
        self.failures = []
        
    def parse_text_field(self, text: str, metric_type: str) -> Optional[Tuple[int, float]]:
        """
        Parse a single text field to extract period and percentage value
        
        Args:
            text: Text to parse (e.g., "10 Years: 21.0%")
            metric_type: Type of metric (compounded_sales_growth, etc.)
            
        Returns:
            Tuple of (period_years, value_pct) or None if no match
        """
        if not text or not isinstance(text, str):
            return None
            
        match = self.PATTERN.search(text)
        if match:
            period_years = int(match.group(1))
            value_pct = float(match.group(2))
            return (period_years, value_pct)
        
        return None
    
    def parse_company(self, company_id: int, analysis_row: Dict) -> List[Dict]:
        """
        Parse all metric fields for a single company
        
        Args:
            company_id: Company identifier
            analysis_row: Dictionary with fields: compounded_sales_growth, 
                         compounded_profit_growth, stock_price_cagr, roe
                         
        Returns:
            List of parsed metrics
        """
        results = []
        fields_to_parse = {
            'compounded_sales_growth': 'revenue_cagr',
            'compounded_profit_growth': 'pat_cagr',
            'stock_price_cagr': 'eps_cagr',
            'roe': 'roe'
        }
        
        for field_name, metric_type in fields_to_parse.items():
            text = analysis_row.get(field_name, '')
            
            parsed = self.parse_text_field(text, metric_type)
            if parsed:
                period_years, value_pct = parsed
                results.append({
                    'company_id': company_id,
                    'metric_type': metric_type,
                    'period_years': period_years,
                    'value_pct': value_pct,
                    'raw_text': text
                })
            else:
                # Log failure
                if text:  # Only log if there was text that didn't match
                    self.failures.append({
                        'company_id': company_id,
                        'field_name': field_name,
                        'metric_type': metric_type,
                        'raw_text': text,
                        'parse_status': 'NO_MATCH'
                    })
        
        return results
    
    def cross_validate_cagr(self, parsed_df: pd.DataFrame, 
                           computed_df: pd.DataFrame, 
                           threshold_pct: float = 5.0) -> pd.DataFrame:
        """
        Cross-validate parsed CAGR values against computed CAGR from Ratio Engine
        Flag divergence > threshold_pct for manual review
        
        Args:
            parsed_df: DataFrame with parsed values (company_id, metric_type, value_pct)
            computed_df: DataFrame with computed values from ratio engine 
                        (company_id, revenue_cagr_5yr, pat_cagr_5yr, eps_cagr_5yr)
            threshold_pct: Divergence threshold (default 5%)
            
        Returns:
            DataFrame with validation results
        """
        validations = []
        
        # Map metric types to computed column names
        metric_mapping = {
            'revenue_cagr': 'revenue_cagr_5yr',
            'pat_cagr': 'pat_cagr_5yr',
            'eps_cagr': 'eps_cagr_5yr'
        }
        
        for idx, parsed_row in parsed_df.iterrows():
            company_id = parsed_row['company_id']
            metric_type = parsed_row['metric_type']
            parsed_value = parsed_row['value_pct']
            
            # Skip ROE validation - not a CAGR metric
            if metric_type == 'roe':
                validations.append({
                    'company_id': company_id,
                    'metric_type': metric_type,
                    'parsed_value': parsed_value,
                    'computed_value': None,
                    'divergence_pct': None,
                    'validation_flag': 'NOT_APPLICABLE'
                })
                continue
            
            computed_col = metric_mapping.get(metric_type)
            if not computed_col:
                continue
            
            # Find matching company in computed data
            computed_row = computed_df[computed_df['company_id'] == company_id]
            
            if computed_row.empty:
                validations.append({
                    'company_id': company_id,
                    'metric_type': metric_type,
                    'parsed_value': parsed_value,
                    'computed_value': None,
                    'divergence_pct': None,
                    'validation_flag': 'COMPANY_NOT_FOUND'
                })
            else:
                computed_value = computed_row[computed_col].iloc[0]
                
                if pd.isna(computed_value):
                    validations.append({
                        'company_id': company_id,
                        'metric_type': metric_type,
                        'parsed_value': parsed_value,
                        'computed_value': None,
                        'divergence_pct': None,
                        'validation_flag': 'COMPUTED_VALUE_NA'
                    })
                else:
                    divergence = abs(parsed_value - computed_value)
                    divergence_pct = (divergence / abs(computed_value)) * 100 if computed_value != 0 else divergence
                    
                    flag = 'FLAGGED_REVIEW' if divergence_pct > threshold_pct else 'OK'
                    
                    validations.append({
                        'company_id': company_id,
                        'metric_type': metric_type,
                        'parsed_value': parsed_value,
                        'computed_value': computed_value,
                        'divergence_pct': round(divergence_pct, 2),
                        'validation_flag': flag
                    })
        
        return pd.DataFrame(validations)
    
    def parse_analysis_file(self, analysis_file: Path, 
                           computed_ratios_df: pd.DataFrame = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Main entry point: parse analysis.xlsx and generate outputs
        
        Args:
            analysis_file: Path to analysis.xlsx
            computed_ratios_df: Optional DataFrame with computed ratios for cross-validation
            
        Returns:
            Tuple of (parsed_df, failures_df, validation_df)
        """
        logger.info(f"Starting analysis text parsing from {analysis_file}")
        
        try:
            # Read analysis file
            df = pd.read_excel(analysis_file)
            logger.info(f"Loaded {len(df)} rows from analysis file")
            
            # Parse each company
            self.parsed_data = []
            self.failures = []
            
            for idx, row in df.iterrows():
                company_id = row.get('company_id') or row.get('id') or idx
                parsed_metrics = self.parse_company(company_id, row.to_dict())
                self.parsed_data.extend(parsed_metrics)
            
            # Create output DataFrames
            parsed_df = pd.DataFrame(self.parsed_data)
            if parsed_df.empty:
                logger.warning("No data parsed from analysis file")
                parsed_df = pd.DataFrame(columns=['company_id', 'metric_type', 'period_years', 'value_pct'])
            
            failures_df = pd.DataFrame(self.failures)
            if failures_df.empty:
                failures_df = pd.DataFrame(columns=['company_id', 'field_name', 'metric_type', 'raw_text', 'parse_status'])
            
            # Cross-validate if computed data provided
            validation_df = pd.DataFrame()
            if computed_ratios_df is not None and not parsed_df.empty:
                logger.info("Starting CAGR cross-validation")
                validation_df = self.cross_validate_cagr(parsed_df, computed_ratios_df)
                logger.info(f"Validation complete: {len(validation_df)} validations")
            
            logger.info(f"Parsing complete: {len(parsed_df)} metrics parsed, {len(failures_df)} failures")
            return parsed_df, failures_df, validation_df
            
        except Exception as e:
            logger.error(f"Error parsing analysis file: {e}")
            raise


def parse_analysis_and_generate_outputs(analysis_file_path: str, 
                                       computed_ratios_file: Optional[str] = None,
                                       output_dir: str = 'output') -> None:
    """
    Convenience function to parse analysis and generate CSV outputs
    
    Args:
        analysis_file_path: Path to analysis.xlsx
        computed_ratios_file: Path to computed ratios (from ratio engine)
        output_dir: Output directory for CSVs
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    parser = AnalysisTextParser()
    
    # Load computed ratios if provided
    computed_df = None
    if computed_ratios_file:
        computed_df = pd.read_csv(computed_ratios_file)
    
    # Parse analysis
    parsed_df, failures_df, validation_df = parser.parse_analysis_file(
        Path(analysis_file_path), 
        computed_df
    )
    
    # Save outputs
    parsed_df.to_csv(output_path / 'analysis_parsed.csv', index=False)
    logger.info(f"Saved parsed data to {output_path / 'analysis_parsed.csv'}")
    
    failures_df.to_csv(output_path / 'parse_failures.csv', index=False)
    logger.info(f"Saved failures to {output_path / 'parse_failures.csv'}")
    
    if not validation_df.empty:
        validation_df.to_csv(output_path / 'cagr_validation.csv', index=False)
        logger.info(f"Saved validation results to {output_path / 'cagr_validation.csv'}")
        
        # Log flagged items
        flagged = validation_df[validation_df['validation_flag'] == 'FLAGGED_REVIEW']
        if len(flagged) > 0:
            logger.warning(f"FLAGGED FOR REVIEW: {len(flagged)} divergences > 5%")
            logger.warning(flagged.to_string())


if __name__ == '__main__':
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        analysis_file = sys.argv[1]
        computed_file = sys.argv[2] if len(sys.argv) > 2 else None
        parse_analysis_and_generate_outputs(analysis_file, computed_file)
    else:
        print("Usage: python parser.py <analysis.xlsx> [computed_ratios.csv]")
