"""
Day 33: Company Tearsheet PDF Generation
Two-page PDF template with comprehensive company analysis
Page 1: Header, KPI tiles, and financial charts
Page 2: Balance sheet, cash flow waterfall, pros/cons, and capital allocation badge
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor, black, white, red, green, gray
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.pdfgen import canvas
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompanyTearsheet:
    """
    Generates a two-page company tearsheet PDF with ReportLab
    """
    
    # Colors
    NAVY = HexColor('#001f3f')
    LIGHT_BLUE = HexColor('#e8f4f8')
    GREEN = HexColor('#2ecc71')
    RED = HexColor('#e74c3c')
    GRAY = HexColor('#95a5a6')
    
    def __init__(self, company_id: int, company_name: str, ticker: str):
        """
        Initialize tearsheet for a company
        
        Args:
            company_id: Company ID
            company_name: Full company name
            ticker: Stock ticker symbol
        """
        self.company_id = company_id
        self.company_name = company_name
        self.ticker = ticker
        self.data = {}
        self.pros = []
        self.cons = []
    
    def load_company_data(self, row: Dict) -> None:
        """Load financial data for the company"""
        self.data = row
    
    def load_pros_cons(self, pros: List[str], cons: List[str]) -> None:
        """Load pros and cons"""
        self.pros = pros[:5]  # Max 5 pros per page
        self.cons = cons[:5]  # Max 5 cons per page
    
    def _create_header_page1(self, canvas: Canvas, page_width: float) -> float:
        """
        Create navy header bar on page 1
        
        Args:
            canvas: ReportLab Canvas object
            page_width: Page width in points
            
        Returns:
            Y position after header
        """
        header_height = 0.8 * inch
        
        # Draw navy background
        canvas.setFillColor(self.NAVY)
        canvas.rect(0, page_width - letter[1] + 10*cm, page_width, header_height, fill=1)
        
        # Add company name and ticker
        canvas.setFillColor(white)
        canvas.setFont("Helvetica-Bold", 24)
        canvas.drawString(0.5*inch, letter[1] - 0.5*inch, self.company_name)
        
        canvas.setFont("Helvetica", 14)
        canvas.drawString(0.5*inch, letter[1] - 0.7*inch, f"Ticker: {self.ticker}")
        
        return letter[1] - header_height - 0.3*inch
    
    def _create_kpi_tiles(self, canvas: Canvas, y_pos: float) -> float:
        """
        Create 6 KPI tiles in 2 rows of 3
        
        Args:
            canvas: Canvas object
            y_pos: Starting Y position
            
        Returns:
            Y position after KPI tiles
        """
        kpis = [
            ('ROE', self.data.get('return_on_equity_pct', 0), '%'),
            ('ROCE', self.data.get('return_on_capital_employed_pct', 0), '%'),
            ('D/E Ratio', self.data.get('debt_to_equity', 0), ''),
            ('OPM', self.data.get('operating_profit_margin_pct', 0), '%'),
            ('ICR', self.data.get('interest_coverage', 0), 'x'),
            ('FCF', self.data.get('free_cash_flow_cr', 0), 'Cr'),
        ]
        
        tile_width = 1.8 * inch
        tile_height = 0.8 * inch
        spacing = 0.25 * inch
        
        for i, (label, value, unit) in enumerate(kpis):
            row = i // 3
            col = i % 3
            
            x = 0.5 * inch + col * (tile_width + spacing)
            y = y_pos - row * (tile_height + spacing)
            
            # Draw tile background
            canvas.setFillColor(self.LIGHT_BLUE)
            canvas.rect(x, y - tile_height, tile_width, tile_height, fill=1)
            
            # Draw tile border
            canvas.setStrokeColor(self.NAVY)
            canvas.setLineWidth(1)
            canvas.rect(x, y - tile_height, tile_width, tile_height)
            
            # Add label
            canvas.setFillColor(self.NAVY)
            canvas.setFont("Helvetica-Bold", 10)
            canvas.drawString(x + 0.1*inch, y - 0.25*inch, label)
            
            # Add value
            canvas.setFont("Helvetica-Bold", 16)
            value_str = f"{value:.1f}" if isinstance(value, (int, float)) else str(value)
            canvas.drawString(x + 0.1*inch, y - 0.55*inch, f"{value_str} {unit}")
        
        return y_pos - 2 * (tile_height + spacing) - 0.3*inch
    
    def _draw_chart_placeholder(self, canvas: Canvas, x: float, y: float, 
                               width: float, height: float, title: str) -> None:
        """
        Draw a placeholder for charts (would be replaced with actual chart data)
        
        Args:
            canvas: Canvas object
            x, y: Position
            width, height: Dimensions
            title: Chart title
        """
        # Draw box
        canvas.setFillColor(self.LIGHT_BLUE)
        canvas.rect(x, y - height, width, height, fill=1)
        
        canvas.setStrokeColor(self.NAVY)
        canvas.setLineWidth(1)
        canvas.rect(x, y - height, width, height)
        
        # Add title
        canvas.setFillColor(self.NAVY)
        canvas.setFont("Helvetica-Bold", 11)
        canvas.drawString(x + 0.1*inch, y - 0.2*inch, title)
        
        # Add placeholder text
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(gray)
        canvas.drawString(x + 0.3*inch, y - 0.6*inch, "[Chart: 10-Year Trend]")
    
    def _create_page1(self, filename: str) -> None:
        """Create page 1 of tearsheet"""
        c = Canvas(filename, pagesize=letter)
        page_width, page_height = letter
        
        # Header
        y = self._create_header_page1(c, page_width)
        
        # KPI Tiles (2 rows x 3 columns)
        y = self._create_kpi_tiles(c, y)
        
        # Charts: 10-Year Revenue and Net Profit (side by side)
        chart_height = 1.8 * inch
        chart_width = 2.8 * inch
        spacing = 0.3 * inch
        
        self._draw_chart_placeholder(c, 0.5*inch, y, chart_width, chart_height, "10-Year Revenue Trend")
        self._draw_chart_placeholder(c, 0.5*inch + chart_width + spacing, y, chart_width, chart_height, 
                                     "10-Year Net Profit Trend")
        
        y -= chart_height + spacing + 0.2*inch
        
        # ROE and ROCE Dual-Axis Chart
        self._draw_chart_placeholder(c, 0.5*inch, y, 2*chart_width + spacing, 1.5*inch, 
                                     "ROE vs ROCE Comparison (5-Year)")
        
        c.save()
    
    def _create_page2(self, filename: str) -> None:
        """Create page 2 of tearsheet"""
        c = Canvas(filename, pagesize=letter, append=1)
        page_width, page_height = letter
        
        y = page_height - 0.5*inch
        
        # Balance Sheet Composition
        y -= 0.2*inch
        c.setFillColor(self.NAVY)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0.5*inch, y, "Balance Sheet Composition")
        
        y -= 1.5*inch
        self._draw_chart_placeholder(c, 0.5*inch, y, 2.8*inch, 1.3*inch, "Assets & Liabilities (Stacked %)")
        
        # Cash Flow Waterfall
        y -= 1.8*inch
        c.setFillColor(self.NAVY)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0.5*inch, y, "Cash Flow Waterfall (Latest Year)")
        
        y -= 1.2*inch
        self._draw_chart_placeholder(c, 0.5*inch, y, 2.8*inch, 1.0*inch, "CFO → CFI → CFF → Net Change")
        
        # Pros Section
        y -= 1.5*inch
        c.setFillColor(self.NAVY)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0.5*inch, y, "Key Strengths")
        
        y -= 0.25*inch
        for pro in self.pros:
            c.setFillColor(self.GREEN)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(0.6*inch, y, "•")
            c.setFillColor(black)
            c.setFont("Helvetica", 9)
            # Wrap text
            text = pro[:70] + "..." if len(pro) > 70 else pro
            c.drawString(0.8*inch, y, text)
            y -= 0.22*inch
        
        y -= 0.15*inch
        
        # Cons Section
        c.setFillColor(self.NAVY)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0.5*inch, y, "Key Concerns")
        
        y -= 0.25*inch
        for con in self.cons:
            c.setFillColor(self.RED)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(0.6*inch, y, "•")
            c.setFillColor(black)
            c.setFont("Helvetica", 9)
            # Wrap text
            text = con[:70] + "..." if len(con) > 70 else con
            c.drawString(0.8*inch, y, text)
            y -= 0.22*inch
        
        # Capital Allocation Badge
        badge_y = y - 0.5*inch
        allocation = self.data.get('capital_allocation_label', 'Unknown')
        
        c.setFillColor(self.NAVY)
        c.rect(0.5*inch, badge_y - 0.3*inch, 2*inch, 0.3*inch, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(0.7*inch, badge_y - 0.25*inch, f"Capital Allocation: {allocation}")
        
        # Footer
        c.setFillColor(gray)
        c.setFont("Helvetica", 8)
        c.drawString(0.5*inch, 0.3*inch, f"Generated: {datetime.now().strftime('%Y-%m-%d')} | Confidential")
        
        c.save()
    
    def generate(self, output_file: Path) -> bool:
        """
        Generate the complete two-page tearsheet
        
        Args:
            output_file: Path to output PDF
            
        Returns:
            True if successful
        """
        try:
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Create temporary file for page 1
            temp_file = output_file.parent / f"{output_file.stem}_temp.pdf"
            
            # Create page 1
            self._create_page1(str(temp_file))
            
            # Append page 2
            self._create_page2(str(temp_file))
            
            # Rename to final file
            temp_file.rename(output_file)
            
            logger.info(f"Generated tearsheet: {output_file}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating tearsheet for {self.company_name}: {e}")
            return False


def generate_sample_tearsheets(sample_companies: List[Dict], 
                              output_dir: str = 'reports/tearsheets') -> List[Path]:
    """
    Generate tearsheets for sample companies
    
    Args:
        sample_companies: List of company dictionaries with data
        output_dir: Output directory
        
    Returns:
        List of generated PDF paths
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    generated_files = []
    
    for company in sample_companies:
        try:
            company_id = company.get('company_id')
            name = company.get('company_name', f'Company {company_id}')
            ticker = company.get('ticker', 'UNKNOWN')
            
            tearsheet = CompanyTearsheet(company_id, name, ticker)
            tearsheet.load_company_data(company)
            
            # Load sample pros/cons
            pros = [
                "Strong revenue growth momentum over 5 years",
                "Consistent improvement in return on equity",
                "Stable dividend backed by positive cash flow",
                "Efficient asset utilization",
                "Strong interest coverage ratio"
            ]
            cons = [
                "Rising debt levels year-over-year",
                "Slight margin pressure in recent quarters",
                "Operating cash flow declining trend",
                "High CapEx intensity relative to peers",
                "Dividend payout at upper limits"
            ]
            
            tearsheet.load_pros_cons(pros, cons)
            
            output_file = output_path / f"{ticker}_tearsheet.pdf"
            if tearsheet.generate(output_file):
                generated_files.append(output_file)
                logger.info(f"✓ {ticker}")
        
        except Exception as e:
            logger.error(f"Failed to generate tearsheet for {company}: {e}")
    
    logger.info(f"\nGenerated {len(generated_files)} tearsheets")
    return generated_files


if __name__ == '__main__':
    # Example usage
    sample_data = [
        {
            'company_id': 1,
            'company_name': 'TCS',
            'ticker': 'TCS',
            'return_on_equity_pct': 22.5,
            'return_on_capital_employed_pct': 18.3,
            'debt_to_equity': 0.15,
            'operating_profit_margin_pct': 21.0,
            'interest_coverage': 45.2,
            'free_cash_flow_cr': 8500,
            'capital_allocation_label': 'Shareholder Returns'
        },
        {
            'company_id': 2,
            'company_name': 'HDFC Bank',
            'ticker': 'HDFCBANK',
            'return_on_equity_pct': 19.8,
            'return_on_capital_employed_pct': 17.1,
            'debt_to_equity': 0.08,
            'operating_profit_margin_pct': 45.0,
            'interest_coverage': 12.5,
            'free_cash_flow_cr': 3200,
            'capital_allocation_label': 'Debt Funded Investment'
        }
    ]
    
    # Generate sample tearsheets
    generate_sample_tearsheets(sample_data)
