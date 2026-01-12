"""
PDF Generation Module for HEO Invoice Management System
Supports bilingual (Arabic/English) invoices with proper RTL text handling
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import os

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    ARABIC_SUPPORT = True
except ImportError:
    ARABIC_SUPPORT = False


class PDFGenerator:
    """PDF invoice generator with Arabic support"""
    
    def __init__(self, fonts_path: Optional[Path] = None):
        """
        Initialize PDF generator
        
        Args:
            fonts_path: Path to fonts directory
        """
        self.fonts_path = fonts_path or Path(__file__).parent.parent / "assets" / "fonts"
        self.page_width, self.page_height = A4
        self.margin = 0.75 * inch
        
        # Register fonts if available
        self._register_fonts()
    
    def _register_fonts(self):
        """Register Arabic and English fonts"""
        self.arabic_font_available = False
        self.english_font_available = False
        
        # Try to register Tajawal (Arabic)
        tajawal_path = self.fonts_path / "Tajawal-Regular.ttf"
        if tajawal_path.exists():
            try:
                pdfmetrics.registerFont(TTFont('Tajawal', str(tajawal_path)))
                self.arabic_font_available = True
            except:
                pass
        
        # Try to register Roboto (English)
        roboto_path = self.fonts_path / "Roboto-Regular.ttf"
        if roboto_path.exists():
            try:
                pdfmetrics.registerFont(TTFont('Roboto', str(roboto_path)))
                self.english_font_available = True
            except:
                pass
    
    def _reshape_arabic(self, text: str) -> str:
        """
        Reshape Arabic text for proper display
        
        Args:
            text: Arabic text
        
        Returns:
            Reshaped text
        """
        if not ARABIC_SUPPORT or not text:
            return text
        
        try:
            reshaped = arabic_reshaper.reshape(text)
            return get_display(reshaped)
        except:
            return text
    
    def _get_font(self, language: str = 'en') -> tuple:
        """
        Get font name and size based on language
        
        Args:
            language: 'ar' for Arabic, 'en' for English
        
        Returns:
            Tuple of (font_name, font_size)
        """
        if language == 'ar' and self.arabic_font_available:
            return ('Tajawal', 11)
        elif language == 'en' and self.english_font_available:
            return ('Roboto', 10)
        else:
            return ('Helvetica', 10)
    
    def generate_invoice(
        self,
        invoice_data: Dict,
        client_data: Dict,
        company_data: Dict,
        output_path: str
    ) -> str:
        """
        Generate invoice PDF
        
        Args:
            invoice_data: Invoice information
            client_data: Client information
            company_data: Company/settings information
            output_path: Output file path
        
        Returns:
            Path to generated PDF
        """
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Create canvas
        c = canvas.Canvas(output_path, pagesize=A4)
        
        # Draw invoice
        self._draw_header(c, company_data)
        self._draw_invoice_info(c, invoice_data)
        self._draw_client_info(c, client_data)
        self._draw_items_table(c, invoice_data['items'], invoice_data.get('currency', 'USD'))
        self._draw_totals(c, invoice_data)
        self._draw_footer(c, company_data)
        
        # Save PDF
        c.save()
        
        return output_path
    
    def _draw_header(self, c: canvas.Canvas, company_data: Dict):
        """Draw company header matching the reference design"""
        # Blue header box
        c.setFillColor(colors.HexColor('#183475'))
        c.rect(0, self.page_height - 100, self.page_width, 100, fill=True, stroke=False)
        
        # Company name in white
        font_name, _ = self._get_font('en')
        c.setFont(font_name, 16)
        c.setFillColor(colors.white)
        company_name = company_data.get('company_name', 'EL HEKMA ENGINEERING OFFICE Co.')
        c.drawString(self.margin, self.page_height - 30, company_name)
        
        # Company details in smaller white text
        c.setFont(font_name, 8)
        y_pos = self.page_height - 50
        
        # Build details line
        details = []
        if company_data.get('company_address'):
            details.append(f"Address: {company_data['company_address']}")
        if company_data.get('company_phone'):
            details.append(f"Tel: {company_data['company_phone']}")
        if company_data.get('company_tax_id'):
            details.append(f"VAT#: {company_data['company_tax_id']}")
        
        detail_text = " | ".join(details)
        c.drawString(self.margin, y_pos, detail_text)
        
        # Email if available
        if company_data.get('company_email'):
            c.drawString(self.margin, y_pos - 12, f"Email: {company_data['company_email']}")
        
        # Website
        c.drawString(self.margin, y_pos - 24, "WEB: www.hekma-eng.com")
    
    def _draw_invoice_info(self, c: canvas.Canvas, invoice_data: Dict):
        """Draw invoice information matching the reference design"""
        # Document title (Quotation Request / Invoice)
        y_position = self.page_height - 130
        font_name, _ = self._get_font('en')
        
        # Title box with blue background
        c.setFillColor(colors.HexColor('#183475'))
        c.rect(self.margin, y_position - 20, self.page_width - 2*self.margin, 30, fill=True, stroke=False)
        
        c.setFont(font_name, 14)
        c.setFillColor(colors.white)
        doc_title = invoice_data.get('document_type', 'Quotation Request')
        text_width = c.stringWidth(doc_title, font_name, 14)
        c.drawString((self.page_width - text_width) / 2, y_position - 10, doc_title)
        
        # Invoice details section
        y_position -= 60
        c.setFont(font_name, 9)
        c.setFillColor(colors.black)
        
        # Left side - Client info label
        c.drawString(self.margin, y_position, "Client ref:")
        
        # Right side - Invoice details
        x_right = self.page_width - self.margin
        
        # Date
        invoice_date = invoice_data.get('invoice_date', datetime.now().isoformat())
        if 'T' in invoice_date:
            invoice_date = invoice_date.split('T')[0]
        c.drawRightString(x_right - 100, y_position, "Date:")
        c.drawRightString(x_right, y_position, invoice_date)
        
        # Ref / Invoice Number
        y_position -= 15
        invoice_number = invoice_data.get('invoice_number', 'N/A')
        c.drawRightString(x_right - 100, y_position, "Ref. No.:")
        c.setFont(font_name, 9)
        c.setFillColor(colors.HexColor('#183475'))
        c.drawRightString(x_right, y_position, invoice_number)
        c.setFillColor(colors.black)
        
        # Currency
        y_position -= 15
        currency = invoice_data.get('currency', 'EGP')
        c.drawRightString(x_right - 100, y_position, "Currency:")
        c.drawRightString(x_right, y_position, currency)
    
    def _draw_client_info(self, c: canvas.Canvas, client_data: Dict):
        """Draw client information in a simple format"""
        y_position = self.page_height - 260
        
        font_name, _ = self._get_font('en')
        c.setFont(font_name, 9)
        c.setFillColor(colors.black)
        
        # Client name only (simplified)
        client_name = client_data.get('name', 'N/A')
        c.drawString(self.margin, y_position, client_name)
    
    def _draw_items_table(self, c: canvas.Canvas, items: List[Dict], currency: str):
        """Draw invoice items table matching reference design"""
        y_position = self.page_height - 300
        
        font_name, _ = self._get_font('en')
        
        # Table header with blue background
        c.setFillColor(colors.HexColor('#183475'))
        c.rect(self.margin, y_position - 20, self.page_width - 2*self.margin, 25, fill=True, stroke=False)
        
        c.setFillColor(colors.white)
        c.setFont(font_name, 9)
        
        # Column positions (adjusted for cleaner layout)
        col_positions = {
            '#': self.margin + 10,
            'Code': self.margin + 50,
            'Description': self.margin + 120,
            'Quantity': self.page_width - 300,
            'Unit Price': self.page_width - 200,
            'Total Price': self.page_width - 100
        }
        
        # Draw headers
        c.drawString(col_positions['#'], y_position - 12, "#")
        c.drawString(col_positions['Code'], y_position - 12, "Code")
        c.drawString(col_positions['Description'], y_position - 12, "Description")
        c.drawCentredString(col_positions['Quantity'] + 30, y_position - 12, "Quantity")
        c.drawRightString(col_positions['Unit Price'] + 60, y_position - 12, "Unit Price")
        c.drawRightString(col_positions['Total Price'] + 80, y_position - 12, "Total Price")
        
        # Table rows
        y_position -= 25
        c.setFillColor(colors.black)
        c.setFont(font_name, 9)
        
        # Draw border line
        c.setStrokeColor(colors.HexColor('#E0E0E0'))
        c.setLineWidth(0.5)
        
        for idx, item in enumerate(items, 1):
            y_position -= 25
            
            # Light gray background for alternate rows
            if idx % 2 == 0:
                c.setFillColor(colors.HexColor('#F8F9FA'))
                c.rect(self.margin, y_position - 18, self.page_width - 2*self.margin, 25, fill=True, stroke=False)
                c.setFillColor(colors.black)
            
            # Draw row border
            c.line(self.margin, y_position - 18, self.page_width - self.margin, y_position - 18)
            
            # Item number
            c.drawString(col_positions['#'], y_position, str(idx))
            
            # Code (SKU or product ID)
            code = item.get('sku', item.get('product_id', ''))
            c.drawString(col_positions['Code'], y_position, str(code))
            
            # Description
            desc = item.get('product_name', '')
            if len(desc) > 35:
                desc = desc[:32] + "..."
            c.drawString(col_positions['Description'], y_position, desc)
            
            # Quantity
            qty = f"{item.get('quantity', 0):.2f}"
            c.drawCentredString(col_positions['Quantity'] + 30, y_position, qty)
            
            # Unit price
            unit_price = f"{item.get('unit_price', 0):.2f}"
            c.drawRightString(col_positions['Unit Price'] + 60, y_position, unit_price)
            
            # Total
            total = f"{item.get('total', 0):.2f}"
            c.drawRightString(col_positions['Total Price'] + 80, y_position, total)
        
        # Bottom border
        y_position -= 25
        c.line(self.margin, y_position, self.page_width - self.margin, y_position)
    
    def _draw_totals(self, c: canvas.Canvas, invoice_data: Dict):
        """Draw invoice totals matching reference design"""
        # Position totals at bottom right
        y_position = 200
        x_right = self.page_width - self.margin
        
        font_name, _ = self._get_font('en')
        currency = invoice_data.get('currency', 'EGP')
        
        # Sub-total row
        c.setFont(font_name, 9)
        c.setFillColor(colors.black)
        c.drawString(x_right - 200, y_position, "Sub-Total")
        c.drawRightString(x_right, y_position, f"{invoice_data.get('subtotal', 0):,.2f} LE")
        
        # Sales (Tax) row
        y_position -= 20
        tax_percent = invoice_data.get('tax', 0)
        c.drawString(x_right - 200, y_position, f"Sales ({tax_percent}%)")
        tax_amount = (invoice_data['subtotal'] * tax_percent) / 100
        c.drawRightString(x_right, y_position, f"{tax_amount:,.2f} LE")
        
        # Discount row
        y_position -= 20
        discount_percent = invoice_data.get('discount', 0)
        c.drawString(x_right - 200, y_position, f"Discount ({discount_percent}%)")
        discount_amount = (invoice_data['subtotal'] * discount_percent) / 100
        c.drawRightString(x_right, y_position, f"{discount_amount:,.2f} LE")
        
        # Draw horizontal line before total
        y_position -= 10
        c.setStrokeColor(colors.HexColor('#183475'))
        c.setLineWidth(2)
        c.line(x_right - 200, y_position, x_right, y_position)
        
        # NET TOTAL row (highlighted)
        y_position -= 25
        c.setFillColor(colors.HexColor('#183475'))
        c.rect(x_right - 200, y_position - 5, 200, 25, fill=True, stroke=False)
        
        c.setFont(font_name, 11)
        c.setFillColor(colors.white)
        c.drawString(x_right - 190, y_position + 5, "NET TOTAL:")
        c.drawRightString(x_right - 10, y_position + 5, f"{invoice_data.get('total', 0):,.2f} LE")
        
        c.setFillColor(colors.black)
    
    def _draw_footer(self, c: canvas.Canvas, company_data: Dict):
        """Draw footer with seller information"""
        y_position = 120
        
        font_name, _ = self._get_font('en')
        c.setFont(font_name, 9)
        c.setFillColor(colors.black)
        
        # THE SELLER section
        c.drawString(self.margin, y_position, "THE SELLER")
        
        y_position -= 20
        seller_name = company_data.get('company_name', 'EL HEKMA ENGINEERING OFFICE Co.')
        c.drawString(self.margin, y_position, seller_name)
        
        # Signature line
        y_position -= 25
        c.drawString(self.margin, y_position, "Signature: _______________________")
        
        # Date
        y_position -= 20
        from datetime import datetime
        current_date = datetime.now().strftime("%Y-%m-%d")
        c.drawString(self.margin, y_position, f"Date: {current_date}")
        
        # Watermark in center (HEO)
        c.saveState()
        c.setFont(font_name, 80)
        c.setFillColor(colors.HexColor('#E0E0E0'))
        c.setStrokeColor(colors.HexColor('#E0E0E0'))
        watermark = "HEO"
        text_width = c.stringWidth(watermark, font_name, 80)
        c.drawString((self.page_width - text_width) / 2, 300, watermark)
        c.restoreState()
        
        # Footer note
        y_position -= 30
        c.setFont(font_name, 7)
        c.setFillColor(colors.grey)
        footer_note = "This is an electronic invoice. Powered by HEO System."
        text_width = c.stringWidth(footer_note, font_name, 7)
        c.drawString((self.page_width - text_width) / 2, self.margin, footer_note)
    
    def _get_status_color(self, status: str) -> str:
        """Get color for invoice status"""
        colors_map = {
            'Pending': '#FF6A3D',
            'Paid': '#00C17C',
            'Cancelled': '#DC3545',
            'Draft': '#6C757D'
        }
        return colors_map.get(status, '#6C757D')


# Helper function for easy PDF generation
def generate_invoice_pdf(
    invoice_data: Dict,
    client_data: Dict,
    company_data: Dict,
    output_path: str
) -> str:
    """
    Generate invoice PDF (convenience function)
    
    Args:
        invoice_data: Invoice information
        client_data: Client information  
        company_data: Company/settings information
        output_path: Output file path
    
    Returns:
        Path to generated PDF
    """
    generator = PDFGenerator()
    return generator.generate_invoice(invoice_data, client_data, company_data, output_path)
