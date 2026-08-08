"""
Day 34 & 35: Batch Report Generation and Portfolio Summary
Main entry points for batch tearsheet generation and portfolio summary PDF
"""

import pandas as pd
from pathlib import Path
from typing import List
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class BatchReportGenerator:
    """
    Manages batch generation of tearsheets, sector reports, and portfolio summary
    """
    
    def __init__(self, output_dir: str = 'reports'):
        """Initialize batch generator"""
        self.output_dir = Path(output_dir)
        self.tearsheets_dir = self.output_dir / 'tearsheets'
        self.sector_dir = self.output_dir / 'sector'
        self.portfolio_dir = self.output_dir / 'portfolio'
        
        # Create directories
        for d in [self.tearsheets_dir, self.sector_dir, self.portfolio_dir]:
            d.mkdir(parents=True, exist_ok=True)
        
        self.generated_tearsheets = []
        self.skipped_companies = []
    
    def generate_company_tearsheets(self, financial_df: pd.DataFrame, 
                                   pros_cons_df: pd.DataFrame = None,
                                   min_years_data: int = 3) -> None:
        """
        Generate tearsheets for all 92 companies
        
        Args:
            financial_df: Financial data for all companies
            pros_cons_df: Optional DataFrame with pros/cons
            min_years_data: Minimum years of data required
        """
        from .tearsheet import CompanyTearsheet
        
        logger.info(f"Starting batch tearsheet generation for {len(financial_df)} companies...")
        
        for idx, row in financial_df.iterrows():
            try:
                company_id = row.get('company_id')
                ticker = row.get('ticker', f'CO{company_id}')
                name = row.get('company_name', ticker)
                
                # Check if minimum data available
                data_points = row.notna().sum()
                if data_points < min_years_data:
                    self.skipped_companies.append({
                        'ticker': ticker,
                        'company_id': company_id,
                        'reason': f'Insufficient data ({data_points} < {min_years_data} years)'
                    })
                    logger.warning(f"⊘ {ticker} - Insufficient data")
                    continue
                
                # Create tearsheet
                tearsheet = CompanyTearsheet(company_id, name, ticker)
                tearsheet.load_company_data(row.to_dict())
                
                # Load pros/cons if available
                if pros_cons_df is not None:
                    company_pros = pros_cons_df[
                        (pros_cons_df['company_id'] == company_id) & 
                        (pros_cons_df['type'] == 'pro')
                    ]['text'].tolist()
                    
                    company_cons = pros_cons_df[
                        (pros_cons_df['company_id'] == company_id) & 
                        (pros_cons_df['type'] == 'con')
                    ]['text'].tolist()
                    
                    tearsheet.load_pros_cons(company_pros, company_cons)
                
                # Generate PDF
                output_file = self.tearsheets_dir / f"{ticker}_tearsheet.pdf"
                if tearsheet.generate(output_file):
                    # Verify file size
                    file_size = output_file.stat().st_size
                    if file_size >= 30000:  # At least 30 KB
                        self.generated_tearsheets.append(output_file)
                        logger.info(f"✓ {ticker} ({file_size / 1000:.1f} KB)")
                    else:
                        logger.warning(f"⊘ {ticker} - File too small ({file_size} bytes)")
                        self.skipped_companies.append({
                            'ticker': ticker,
                            'company_id': company_id,
                            'reason': f'PDF too small ({file_size} bytes)'
                        })
            
            except Exception as e:
                logger.error(f"✗ Error generating tearsheet for {row.get('ticker', 'UNKNOWN')}: {e}")
                self.skipped_companies.append({
                    'ticker': row.get('ticker', 'UNKNOWN'),
                    'company_id': row.get('company_id'),
                    'reason': str(e)
                })
        
        logger.info(f"\nBatch tearsheet generation complete:")
        logger.info(f"  Generated: {len(self.generated_tearsheets)} tearsheets")
        logger.info(f"  Skipped: {len(self.skipped_companies)} companies")
    
    def generate_sector_reports(self, financial_df: pd.DataFrame) -> None:
        """Generate sector reports"""
        from .sector_report import generate_sector_reports
        
        logger.info("Generating sector reports...")
        generated = generate_sector_reports(financial_df, str(self.sector_dir))
        logger.info(f"Generated {len(generated)} sector reports")
    
    def generate_portfolio_summary(self, financial_df: pd.DataFrame) -> None:
        """
        Generate portfolio summary PDF with one page per company
        
        Args:
            financial_df: Financial data for all companies
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.lib.colors import HexColor, black, gray, green, red, white
        
        logger.info("Generating portfolio summary PDF...")
        
        try:
            output_file = self.portfolio_dir / 'portfolio_summary.pdf'
            
            # Sort by ticker
            df_sorted = financial_df.sort_values('ticker' if 'ticker' in financial_df.columns else 'company_id')
            
            c = canvas.Canvas(str(output_file), pagesize=letter)
            page_width, page_height = letter
            
            NAVY = HexColor('#001f3f')
            GREEN = HexColor('#2ecc71')
            RED = HexColor('#e74c3c')
            
            for idx, row in df_sorted.iterrows():
                # Page break (except first page)
                if idx > 0:
                    c.showPage()
                
                y = page_height - 0.5*inch
                
                # Header
                ticker = row.get('ticker', f"CO{row.get('company_id')}")
                sector = row.get('sector', 'N/A')
                
                c.setFillColor(NAVY)
                c.setFont("Helvetica-Bold", 16)
                c.drawString(0.5*inch, y, f"{ticker}")
                
                c.setFont("Helvetica", 10)
                c.drawString(3.0*inch, y, f"Sector: {sector}")
                
                y -= 0.4*inch
                
                # KPIs
                kpis = [
                    ('ROE', row.get('return_on_equity_pct', 0), '%'),
                    ('ROCE', row.get('return_on_capital_employed_pct', 0), '%'),
                    ('OPM', row.get('operating_profit_margin_pct', 0), '%'),
                    ('D/E', row.get('debt_to_equity', 0), ''),
                    ('ICR', row.get('interest_coverage', 0), 'x'),
                    ('Div Yield', row.get('dividend_yield_pct', 0), '%'),
                ]
                
                c.setFont("Helvetica-Bold", 11)
                c.setFillColor(NAVY)
                c.drawString(0.5*inch, y, "Key Metrics:")
                
                y -= 0.3*inch
                for i, (label, value, unit) in enumerate(kpis):
                    col = i % 3
                    if i > 0 and col == 0:
                        y -= 0.25*inch
                    
                    x = 0.5*inch + col * 1.8*inch
                    c.setFont("Helvetica", 9)
                    value_str = f"{value:.1f}" if isinstance(value, (int, float)) else str(value)
                    
                    # Determine color based on performance
                    if label in ['ROE', 'ROCE', 'OPM'] and value > 20:
                        c.setFillColor(GREEN)
                    elif label == 'D/E' and value > 2:
                        c.setFillColor(RED)
                    else:
                        c.setFillColor(black)
                    
                    c.drawString(x, y, f"{label}: {value_str} {unit}")
                
                y -= 0.8*inch
                
                # Trend indicators (simplified)
                c.setFont("Helvetica-Bold", 11)
                c.setFillColor(NAVY)
                c.drawString(0.5*inch, y, "Trend Indicators (Latest Year):")
                
                y -= 0.3*inch
                c.setFont("Helvetica", 9)
                
                trends = [
                    ('Revenue Growth', row.get('revenue_cagr_5yr', 0) > 10),
                    ('Profit Growth', row.get('pat_cagr_5yr', 0) > 15),
                    ('FCF Positive', row.get('free_cash_flow_cr', 0) > 0),
                    ('Healthy D/E', row.get('debt_to_equity', 0) < 1.5),
                ]
                
                for trend_name, is_positive in trends:
                    if is_positive:
                        c.setFillColor(GREEN)
                        indicator = "↑ UP"
                    else:
                        c.setFillColor(RED)
                        indicator = "↓ DOWN"
                    
                    c.drawString(0.7*inch, y, f"• {trend_name}: {indicator}")
                    y -= 0.25*inch
                
                # Footer
                c.setFillColor(gray)
                c.setFont("Helvetica", 8)
                c.drawString(0.5*inch, 0.3*inch, 
                           f"Portfolio Summary | Page {idx + 1} | Generated: {datetime.now().strftime('%Y-%m-%d')}")
            
            c.save()
            logger.info(f"✓ Portfolio summary saved: {output_file}")
        
        except Exception as e:
            logger.error(f"✗ Error generating portfolio summary: {e}")
    
    def generate_all_reports(self, financial_df: pd.DataFrame, 
                           pros_cons_df: pd.DataFrame = None) -> Dict:
        """
        Master function to generate all reports
        
        Args:
            financial_df: Financial data
            pros_cons_df: Optional pros/cons data
            
        Returns:
            Summary dictionary
        """
        logger.info("=" * 60)
        logger.info("BATCH REPORT GENERATION - SPRINT 5 DAYS 34-35")
        logger.info("=" * 60)
        
        # Generate tearsheets
        self.generate_company_tearsheets(financial_df, pros_cons_df)
        
        # Generate sector reports
        self.generate_sector_reports(financial_df)
        
        # Generate portfolio summary
        self.generate_portfolio_summary(financial_df)
        
        # Save skipped companies report
        if self.skipped_companies:
            skipped_df = pd.DataFrame(self.skipped_companies)
            skipped_file = Path('output') / 'skipped_tearsheets.csv'
            skipped_df.to_csv(skipped_file, index=False)
            logger.info(f"Saved skipped companies list to {skipped_file}")
        
        # Summary
        summary = {
            'total_companies': len(financial_df),
            'generated_tearsheets': len(self.generated_tearsheets),
            'skipped_companies': len(self.skipped_companies),
            'sector_reports': len(list(self.sector_dir.glob('*.pdf'))),
            'portfolio_summary': 1 if (self.portfolio_dir / 'portfolio_summary.pdf').exists() else 0
        }
        
        logger.info("\n" + "=" * 60)
        logger.info("GENERATION COMPLETE")
        logger.info("=" * 60)
        for key, value in summary.items():
            logger.info(f"{key}: {value}")
        
        return summary


if __name__ == '__main__':
    print("Batch report generation module loaded")
