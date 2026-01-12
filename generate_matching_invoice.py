"""
Professional Invoice PDF Generator - Matches INV-20251117-0001.pdf Design
Generates professional invoices with the exact layout and styling
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from pathlib import Path
import datetime
import io


# ============================================================================
# COLORS - Professional Design Matching INV-20251117-0001.pdf
# ============================================================================
BLUE_PRIMARY = colors.HexColor("#1A237E")      # Deep Navy Blue - Headers
BLUE_ACCENT = colors.HexColor("#42A5F5")       # Sky Blue - NET TOTAL
BLUE_LIGHT = colors.HexColor("#E3F2FD")        # Light Blue - Title bg
BLUE_HEADER_BG = colors.HexColor("#F5F5F5")    # Light Grey - Table alternating
GREY_BORDER = colors.HexColor("#BDBDBD")       # Grey borders
GREY_LIGHT = colors.HexColor("#FAFAFA")        # Very light grey
COLOR_TEXT = colors.HexColor("#333333")        # Dark text
COLOR_WHITE = colors.white
WATERMARK_COLOR = colors.HexColor("#E8EAF6")   # Light watermark


# ============================================================================
# SAMPLE DATA - Matches the structure of INV-20251117-0001.pdf
# ============================================================================
INVOICE_DATA = {
    "company": {
        "name": "EL HEKMA ENGINEERING OFFICE Co.",
        "description": "For Medical Devices & Supplies AND Professional Engineering Solutions",
        "address": "41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt",
        "phone": "+201026531004 / +201147304880",
        "fax": "+2027932115",
        "email": "info@heomed.com",
        "website": "www.heomed.com"
    },
    "invoice": {
        "type": "Commercial Invoice",
        "number": "INV-20251117-0001",
        "date": "2025-11-17"
    },
    "client": {
        "name": "Premium Client Ltd.",
        "phone": "+20 123 456 7890",
        "country": "Egypt"
    },
    "items": [
        {
            "number": 1,
            "code": "MED-001",
            "description": "Medical Device - Automatic Blood Pressure Monitor",
            "unit": "pcs",
            "qty": 50,
            "unit_price": 450.00
        },
        {
            "number": 2,
            "code": "MED-002",
            "description": "Thermometer Digital 24 Hours Display",
            "unit": "pcs",
            "qty": 100,
            "unit_price": 85.00
        },
        {
            "number": 3,
            "code": "ENG-001",
            "description": "Engineering Consulting Services - 40 hours",
            "unit": "hrs",
            "qty": 40,
            "unit_price": 200.00
        },
        {
            "number": 4,
            "code": "SUPP-001",
            "description": "Installation and Support Services Package",
            "unit": "package",
            "qty": 2,
            "unit_price": 1500.00
        }
    ],
    "subtotal": 30000.00,
    "tax": 4200.00,
    "discount": 0.00,
    "currency": "EGP",
    "agent_name": "Ahmed Hassan"
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def register_fonts():
    """Register Arabic fonts if available"""
    fonts_dir = Path("assets/fonts")
    if fonts_dir.exists():
        candidates = [
            (fonts_dir / "Tajawal-Regular.ttf", "Tajawal"),
            (fonts_dir / "Amiri-Regular.ttf", "Amiri"),
        ]
        for font_path, font_name in candidates:
            if font_path.exists():
                try:
                    pdfmetrics.registerFont(TTFont(font_name, str(font_path)))
                except Exception as e:
                    pass


def format_currency(value: float, currency: str = "EGP") -> str:
    """Format currency with proper styling"""
    try:
        v = float(value)
    except Exception:
        v = 0.0
    return f"{v:,.2f} <font color='#42A5F5'><b>{currency}</b></font>"


def draw_watermark_and_border(canvas_obj, doc):
    """Draw professional border and watermark"""
    PAGE_WIDTH, PAGE_HEIGHT = A4
    margin = 14
    
    canvas_obj.saveState()
    
    # Draw outer border with rounded corners
    canvas_obj.setStrokeColor(GREY_BORDER)
    canvas_obj.setLineWidth(2)
    canvas_obj.roundRect(
        margin, margin,
        PAGE_WIDTH - 2*margin, PAGE_HEIGHT - 2*margin,
        15, stroke=1, fill=0
    )
    
    # Draw watermark
    try:
        canvas_obj.setFont("Helvetica-Bold", 80)
        canvas_obj.setFillAlpha(0.08)
        canvas_obj.setFillColor(WATERMARK_COLOR)
        
        # Diagonal watermark
        for y in range(-200, int(PAGE_HEIGHT) + 200, 250):
            for x in range(-200, int(PAGE_WIDTH) + 200, 250):
                canvas_obj.saveState()
                canvas_obj.translate(x, y)
                canvas_obj.rotate(45)
                canvas_obj.drawString(0, 0, "HEO SYSTEMS")
                canvas_obj.restoreState()
    except:
        pass
    
    canvas_obj.restoreState()


# ============================================================================
# CREATE INVOICE PDF
# ============================================================================

def create_invoice_pdf(invoice_data, output_filename="invoice.pdf"):
    """
    Create professional invoice PDF matching INV-20251117-0001.pdf design
    
    Args:
        invoice_data: Dictionary with invoice information
        output_filename: Output PDF filename
    """
    
    register_fonts()
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        rightMargin=14*mm,
        leftMargin=14*mm,
        topMargin=14*mm,
        bottomMargin=14*mm,
        title="Invoice"
    )
    
    story = []
    
    # Get A4 width for calculations
    content_width = A4[0] - 28*mm
    
    # ========================================================================
    # DEFINE STYLES
    # ========================================================================
    
    h1_style = ParagraphStyle(
        'H1',
        fontName='Helvetica-Bold',
        fontSize=21,
        textColor=BLUE_PRIMARY,
        alignment=TA_CENTER,
        spaceAfter=10
    )
    
    h2_style = ParagraphStyle(
        'H2',
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=BLUE_PRIMARY,
        spaceAfter=6
    )
    
    company_info_style = ParagraphStyle(
        'CompanyInfo',
        fontName='Helvetica',
        fontSize=9,
        textColor=COLOR_TEXT,
        alignment=TA_LEFT,
        spaceAfter=2
    )
    
    normal_style = ParagraphStyle(
        'Normal',
        fontName='Helvetica',
        fontSize=10,
        textColor=COLOR_TEXT,
        spaceAfter=2
    )
    
    table_header_style = ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=COLOR_WHITE,
        alignment=TA_CENTER
    )
    
    table_cell_style = ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=10,
        alignment=TA_RIGHT
    )
    
    table_left_style = ParagraphStyle(
        'TableLeft',
        fontName='Helvetica',
        fontSize=10,
        alignment=TA_LEFT
    )
    
    # ========================================================================
    # COMPANY HEADER
    # ========================================================================
    
    company = invoice_data['company']
    
    # Company name
    company_name_para = Paragraph(f"<b>{company['name']}</b>", h2_style)
    story.append(company_name_para)
    
    # Company description
    desc_para = Paragraph(company['description'], company_info_style)
    story.append(desc_para)
    story.append(Spacer(1, 3*mm))
    
    # Company contact info
    contact_info = (
        f"<b>ADDRESS:</b> {company['address']}<br/>"
        f"<b>TEL:</b> {company['phone']} &nbsp;&nbsp; <b>FAX:</b> {company['fax']}<br/>"
        f"<b>EMAIL:</b> {company['email']} &nbsp;&nbsp; <b>WEB:</b> {company['website']}"
    )
    contact_para = Paragraph(contact_info, company_info_style)
    story.append(contact_para)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # INVOICE TITLE
    # ========================================================================
    
    title_table = Table([
        [Paragraph(invoice_data['invoice']['type'], h1_style)]
    ], colWidths=[content_width])
    
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BLUE_ACCENT),
        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    story.append(title_table)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # INVOICE DETAILS
    # ========================================================================
    
    invoice = invoice_data['invoice']
    client = invoice_data['client']
    
    details_data = [
        [
            Paragraph(f"<b>Invoice No:</b><br/>{invoice['number']}", normal_style),
            Paragraph(f"<b>Date:</b><br/>{invoice['date']}", normal_style),
            Paragraph(f"<b>Currency:</b><br/>{invoice_data['currency']}", normal_style),
        ],
        [
            Paragraph(f"<b>Client:</b><br/>{client['name']}", normal_style),
            Paragraph(f"<b>Tel:</b><br/>{client['phone']}", normal_style),
            Paragraph(f"<b>Country:</b><br/>{client['country']}", normal_style),
        ]
    ]
    
    details_table = Table(
        details_data,
        colWidths=[content_width * 0.34, content_width * 0.33, content_width * 0.33]
    )
    
    details_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.7, GREY_BORDER),
        ('GRID', (0, 0), (-1, -1), 0.5, GREY_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_HEADER_BG),
    ]))
    
    story.append(details_table)
    story.append(Spacer(1, 8*mm))
    
    # ========================================================================
    # ITEMS TABLE
    # ========================================================================
    
    # Headers
    headers = [
        Paragraph("#", table_header_style),
        Paragraph("Code", table_header_style),
        Paragraph("Description", table_header_style),
        Paragraph("Unit", table_header_style),
        Paragraph("Quantity", table_header_style),
        Paragraph("Unit Price", table_header_style),
        Paragraph("Total Price", table_header_style),
    ]
    
    items_data = [headers]
    
    # Calculate subtotal
    subtotal = 0
    for item in invoice_data['items']:
        qty = float(item['qty'])
        unit_price = float(item['unit_price'])
        total = qty * unit_price
        subtotal += total
        
        items_data.append([
            str(item['number']),
            item['code'],
            Paragraph(item['description'], table_left_style),
            item['unit'],
            f"{qty:.2f}",
            Paragraph(format_currency(unit_price, ""), table_cell_style),
            Paragraph(format_currency(total, ""), table_cell_style),
        ])
    
    items_table = Table(
        items_data,
        colWidths=[
            content_width * 0.06,   # #
            content_width * 0.11,   # Code
            content_width * 0.35,   # Description
            content_width * 0.10,   # Unit
            content_width * 0.10,   # Quantity
            content_width * 0.12,   # Unit Price
            content_width * 0.16,   # Total Price
        ]
    )
    
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BLUE_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), COLOR_WHITE),
        ('GRID', (0, 0), (-1, -1), 0.5, GREY_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [COLOR_WHITE, BLUE_HEADER_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (1, -1), 'CENTER'),
        ('ALIGN', (4, 1), (-1, -1), 'RIGHT'),
    ]))
    
    story.append(items_table)
    story.append(Spacer(1, 8*mm))
    
    # ========================================================================
    # TOTALS
    # ========================================================================
    
    tax = float(invoice_data['tax'])
    discount = float(invoice_data['discount'])
    net_total = subtotal + tax - discount
    
    totals_data = [
        ["Sub-Total:", format_currency(subtotal, "")],
        ["Sales Tax:", format_currency(tax, "")],
        ["Discount:", format_currency(discount, "")],
    ]
    
    totals_table = Table(
        totals_data,
        colWidths=[content_width * 0.55, content_width * 0.45]
    )
    
    totals_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.8, GREY_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor("#ecedfa")),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    story.append(totals_table)
    story.append(Spacer(1, 8*mm))
    
    # NET TOTAL
    net_total_style = ParagraphStyle(
        'NetTotal',
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=BLUE_ACCENT,
        alignment=TA_RIGHT
    )
    
    net_total_table = Table([
        [
            Paragraph("<b>NET TOTAL:</b>", net_total_style),
            Paragraph(f"<b>{format_currency(net_total, invoice_data['currency'])}</b>", net_total_style)
        ]
    ], colWidths=[content_width * 0.55, content_width * 0.45])
    
    net_total_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_LIGHT),
        ('BOX', (0, 0), (-1, -1), 2, BLUE_ACCENT),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    
    story.append(net_total_table)
    story.append(Spacer(1, 10*mm))
    
    # ========================================================================
    # SELLER SECTION
    # ========================================================================
    
    seller_label_style = ParagraphStyle(
        'SellerLabel',
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=BLUE_PRIMARY
    )
    
    seller_value_style = ParagraphStyle(
        'SellerValue',
        fontName='Helvetica',
        fontSize=10,
        textColor=COLOR_TEXT
    )
    
    seller_data = [
        [Paragraph("<b>THE SELLER</b>", seller_label_style)],
        [Paragraph(company['name'], seller_value_style)],
        [Paragraph(f"Signature: <b>{invoice_data['agent_name']}</b>", seller_value_style)],
        [Paragraph(f"Date: {invoice['date']}", seller_value_style)],
    ]
    
    seller_table = Table(seller_data, colWidths=[content_width - 40])
    
    seller_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, GREY_BORDER),
        ('BACKGROUND', (0, 0), (-1, -1), GREY_LIGHT),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    story.append(seller_table)
    story.append(Spacer(1, 8*mm))
    
    # ========================================================================
    # FOOTER
    # ========================================================================
    
    footer_style = ParagraphStyle(
        'Footer',
        fontName='Helvetica',
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#aaa")
    )
    
    story.append(Paragraph(
        "This is an electronic invoice. Powered by HEO Systems.",
        footer_style
    ))
    
    # ========================================================================
    # BUILD PDF
    # ========================================================================
    
    doc.build(
        story,
        onFirstPage=draw_watermark_and_border,
        onLaterPages=draw_watermark_and_border
    )
    
    print(f"✓ PDF generated successfully: {output_filename}")
    return output_filename


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import sys
    
    output_file = "INV-20251117-0001.pdf"
    
    try:
        create_invoice_pdf(INVOICE_DATA, output_file)
        
        if Path(output_file).exists():
            file_size = Path(output_file).stat().st_size
            print(f"File size: {file_size:,} bytes")
            print(f"Location: {Path(output_file).absolute()}")
        else:
            print("Error: PDF file was not created")
            sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
