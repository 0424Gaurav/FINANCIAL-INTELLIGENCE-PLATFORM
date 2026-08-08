"""
Day 34: Sector Report PDF Generation
Batch sector PDFs with summary metrics and company listings
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white, gray
from reportlab.pdfgen import canvas
from pathlib import Path
from typing import Dict, List
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SectorReport:
    """
    Generates sector-level analysis PDFs
    """
    
    # Colors
    NAVY = HexColor('#001f3f')
    LIGHT_BLUE = HexColor('#e8f4f8')
    
    def __init__(self, sector_name: str):
        """Initialize sector report"""
        self.sector_name = sector_name
        self.companies = []
        self.median_metrics = {}
    
    def add_companies(self, companies: List[Dict]) -> None:
        """Add company data to report"""
        self.companies = companies
    
    def calculate_median_metrics(self) -> None:
        """Calculate median metrics for the sector"""
        if not self.companies:
            return
        
        df = pd.DataFrame(self.companies)
        
        metrics = ['return_on_equity_pct', 'return_on_capital_employed_pct', 
                   'operating_profit_margin_pct', 'debt_to_equity', 'interest_coverage',
                   'free_cash_flow_cr', 'earnings_per_share', 'dividend_payout_ratio_pct']
        
        for metric in metrics:
            if metric in df.columns:
                self.median_metrics[metric] = df[metric].median()
    
    def generate(self, output_file: Path) -> bool:
        """Generate sector report PDF"""
        try:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            c = canvas.Canvas(str(output_file), pagesize=letter)
            page_width, page_height = letter
            
            y = page_height - 0.5*inch
            
            # Header
            c.setFillColor(self.NAVY)
            c.rect(0, page_height - 0.8*inch, page_width, 0.8*inch, fill=1)
            
            c.setFillColor(white)
            c.setFont("Helvetica-Bold", 20)
            c.drawString(0.5*inch, y - 0.3*inch, f"Sector Report: {self.sector_name}")
            
            y -= 1.2*inch
            
            # Median Metrics
            c.setFillColor(self.NAVY)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(0.5*inch, y, "Sector Median Metrics")
            
            y -= 0.3*inch
            c.setFont("Helvetica", 10)
            
            metrics_text = [
                f"ROE: {self.median_metrics.get('return_on_equity_pct', 0):.1f}%",
                f"ROCE: {self.median_metrics.get('return_on_capital_employed_pct', 0):.1f}%",
                f"OPM: {self.median_metrics.get('operating_profit_margin_pct', 0):.1f}%",
                f"D/E: {self.median_metrics.get('debt_to_equity', 0):.2f}",
                f"ICR: {self.median_metrics.get('interest_coverage', 0):.1f}x"
            ]
            
            for metric_text in metrics_text:
                c.drawString(0.7*inch, y, f"• {metric_text}")
                y -= 0.25*inch
            
            y -= 0.3*inch
            
            # Company Listings
            c.setFillColor(self.NAVY)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(0.5*inch, y, f"Companies in Sector ({len(self.companies)})")
            
            y -= 0.3*inch
            c.setFont("Helvetica", 9)
            
            # Company table
            for company in self.companies[:20]:  # Max 20 companies per page
                ticker = company.get('ticker', 'N/A')
                name = company.get('company_name', 'Unknown')
                roe = company.get('return_on_equity_pct', 0)
                roce = company.get('return_on_capital_employed_pct', 0)
                opm = company.get('operating_profit_margin_pct', 0)
                de = company.get('debt_to_equity', 0)
                icr = company.get('interest_coverage', 0)
                eps = company.get('earnings_per_share', 0)
                div_yield = company.get('dividend_yield_pct', 0)
                fcf = company.get('free_cash_flow_cr', 0)
                
                c.drawString(0.7*inch, y, f"{ticker:12} | ROE:{roe:6.1f}% | ROCE:{roce:6.1f}% | OPM:{opm:6.1f}% | D/E:{de:5.2f} | ICR:{icr:5.1f}x")
                y -= 0.2*inch
            
            c.save()
            logger.info(f"Generated sector report: {output_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating sector report for {self.sector_name}: {e}")
            return False


def generate_sector_reports(financial_df: pd.DataFrame, 
                           output_dir: str = 'reports/sector') -> List[Path]:
    """
    Generate sector reports for all sectors
    
    Args:
        financial_df: DataFrame with company financial data
        output_dir: Output directory
        
    Returns:
        List of generated PDF paths
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    generated_files = []
    
    # Group by sector
    sectors = financial_df['sector'].unique() if 'sector' in financial_df.columns else []
    
    for sector in sectors:
        try:
            sector_data = financial_df[financial_df['sector'] == sector]
            
            report = SectorReport(sector)
            report.add_companies(sector_data.to_dict('records'))
            report.calculate_median_metrics()
            
            # Sanitize filename
            safe_sector_name = sector.replace('/', '_').replace(' ', '_')
            output_file = output_path / f"{safe_sector_name}_sector_report.pdf"
            
            if report.generate(output_file):
                generated_files.append(output_file)
                logger.info(f"✓ {sector} ({len(sector_data)} companies)")
        
        except Exception as e:
            logger.error(f"Failed to generate report for sector {sector}: {e}")
    
    logger.info(f"\nGenerated {len(generated_files)} sector reports")
    return generated_files


if __name__ == '__main__':
    print("Sector report generation module loaded")
