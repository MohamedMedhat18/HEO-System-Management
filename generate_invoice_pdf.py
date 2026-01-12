"""
Professional Invoice PDF Generator
Generates PDF invoices matching the elegant commercial design with:
- Company header with branding
- Diagonal watermark repeated across page
- Invoice details section
- Client information
- Items table with pricing
- Summary and totals
- Footer with signature area
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageTemplate, Frame, PageBreak
from reportlab.pdfgen import canvas
import datetime
from pathlib import Path


# ============================================================================
# COLOR SCHEME - Professional Elegant Commercial
# ============================================================================
COLOR_PRIMARY = colors.HexColor("#1A237E")      # Deep Navy Blue
COLOR_ACCENT = colors.HexColor("#42A5F5")       # Sky Blue
COLOR_LIGHT_BG = colors.HexColor("#F5F5F5")     # Light Grey
COLOR_BORDER = colors.HexColor("#BDBDBD")       # Medium Grey
COLOR_WATERMARK = colors.HexColor("#E8EAF6")    # Very Light Blue
COLOR_TEXT = colors.HexColor("#333333")         # Dark Grey
COLOR_WHITE = colors.white
COLOR_BLACK = colors.black


# ============================================================================
# SAMPLE DATA - Ready to use
# ============================================================================
INVOICE_DATA = {
    "company": {
        "name": "HEO SYSTEMS",
        "address": "123 Business Street, Cairo, Egypt",
        "phone": "+20 123 456 7890",
        "tax_id": "Tax ID: 123456789"
    },
    "invoice": {
        "number": "INV-20251222-00066",
        "date": "2025-12-22",
        "currency": "EGP"
    },
    "client": {
        "name": "Premium Client Ltd.",
        "address": "456 Commerce Avenue, Cairo",
        "contact": "contact@client.com",
        "phone": "+20 987 654 3210"
    },
    "items": [
        {"description": "Professional Consulting Services", "qty": 40, "unit_price": 150.00},
        {"description": "System Implementation & Setup", "qty": 80, "unit_price": 200.00},
        {"description": "Training & Documentation", "qty": 20, "unit_price": 100.00},
        {"description": "Support & Maintenance (Monthly)", "qty": 3, "unit_price": 500.00},
    ],
    "notes": "Payment terms: Net 30 days. Thank you for your business."
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def register_fonts():
    """Register custom fonts if available"""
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
                    print(f"Note: Could not register font {font_name}: {e}")


def create_header_style():
    """Create styles for header elements"""
    return ParagraphStyle(
        'CustomHeader',
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=COLOR_PRIMARY,
        spaceAfter=2,
        alignment=TA_CENTER
    )


def create_paragraph_styles():
    """Create reusable paragraph styles"""
    styles = getSampleStyleSheet()
    
    # Company info style
    styles.add(ParagraphStyle(
        name='CompanyInfo',
        fontName='Helvetica',
        fontSize=9,
        textColor=COLOR_TEXT,
        alignment=TA_CENTER,
        spaceAfter=1
    ))
    
    # Section title style
    styles.add(ParagraphStyle(
        name='SectionTitle',
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=COLOR_PRIMARY,
        spaceAfter=6,
        spaceBefore=6
    ))
    
    # Label style
    styles.add(ParagraphStyle(
        name='Label',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=COLOR_PRIMARY,
        spaceAfter=2
    ))
    
    # Normal text style
    styles.add(ParagraphStyle(
        name='NormalText',
        fontName='Helvetica',
        fontSize=9,
        textColor=COLOR_TEXT,
        spaceAfter=2
    ))
    
    # Total amount style
    styles.add(ParagraphStyle(
        name='TotalAmount',
        fontName='Helvetica-Bold',
        fontSize=12,
        textColor=COLOR_PRIMARY,
        alignment=TA_RIGHT,
        spaceAfter=4
    ))
    
    return styles


def draw_watermark(canvas_obj, doc):
    """Draw diagonal watermark repeated across the page"""
    PAGE_WIDTH, PAGE_HEIGHT = A4
    
    canvas_obj.saveState()
    canvas_obj.setFont("Helvetica-Bold", 80)
    canvas_obj.setFillAlpha(0.12)
    canvas_obj.setFillColor(COLOR_WATERMARK)
    
    # Draw watermark diagonally repeated
    import math
    angle = 45  # 45 degree diagonal
    
    y_start = PAGE_HEIGHT
    x_start = -PAGE_WIDTH
    
    # Create grid of watermarks
    spacing = 280  # Spacing between watermarks
    x_pos = x_start
    y_pos = y_start
    
    while y_pos > 0:
        x_pos = x_start
        while x_pos < PAGE_WIDTH + spacing:
            canvas_obj.saveState()
            canvas_obj.translate(x_pos, y_pos)
            canvas_obj.rotate(angle)
            canvas_obj.drawString(0, 0, "ELEGANT LEDGER")
            canvas_obj.restoreState()
            x_pos += spacing
        y_pos -= spacing
    
    canvas_obj.restoreState()


def create_invoice_pdf(data, output_filename):
    """
    Create professional invoice PDF
    
    Args:
        data: Dictionary containing invoice information
        output_filename: Path where PDF will be saved
    """
    
    # Register fonts
    register_fonts()
    
    # Create PDF document
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        rightMargin=15*mm,
        leftMargin=15*mm,
        topMargin=15*mm,
        bottomMargin=15*mm,
        title="Invoice"
    )
    
    # Container for PDF elements
    story = []
    styles = create_paragraph_styles()
    
    # ========================================================================
    # COMPANY HEADER
    # ========================================================================
    
    company_name = Paragraph(
        f"<b>{data['company']['name']}</b>",
        create_header_style()
    )
    story.append(company_name)
    story.append(Spacer(1, 2*mm))
    
    company_info_text = (
        f"{data['company']['address']}<br/>"
        f"Phone: {data['company']['phone']}<br/>"
        f"{data['company']['tax_id']}"
    )
    company_info = Paragraph(company_info_text, styles['CompanyInfo'])
    story.append(company_info)
    story.append(Spacer(1, 6*mm))
    
    # Divider line
    divider_data = [["_" * 100]]
    divider = Table(divider_data, colWidths=[17*mm])
    divider.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), COLOR_BORDER),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(divider)
    story.append(Spacer(1, 4*mm))
    
    # ========================================================================
    # INVOICE DETAILS SECTION (3-column layout)
    # ========================================================================
    
    invoice_number = f"<b>Invoice No:</b><br/>{data['invoice']['number']}"
    invoice_date = f"<b>Date:</b><br/>{data['invoice']['date']}"
    invoice_currency = f"<b>Currency:</b><br/>{data['invoice']['currency']}"
    
    invoice_details = Table([
        [
            Paragraph(invoice_number, styles['NormalText']),
            Paragraph(invoice_date, styles['NormalText']),
            Paragraph(invoice_currency, styles['NormalText']),
        ]
    ], colWidths=[5.5*cm, 5.5*cm, 5.5*cm])
    
    invoice_details.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), COLOR_LIGHT_BG),
        ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
    ]))
    
    story.append(invoice_details)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # CLIENT DETAILS SECTION
    # ========================================================================
    
    client_title = Paragraph("<b>BILL TO:</b>", styles['SectionTitle'])
    story.append(client_title)
    
    client_info_text = (
        f"<b>{data['client']['name']}</b><br/>"
        f"{data['client']['address']}<br/>"
        f"Email: {data['client']['contact']}<br/>"
        f"Phone: {data['client']['phone']}"
    )
    client_info = Paragraph(client_info_text, styles['NormalText'])
    story.append(client_info)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # ITEMS TABLE
    # ========================================================================
    
    # Table header
    table_data = [[
        Paragraph("<b>Description</b>", styles['Label']),
        Paragraph("<b>Qty</b>", styles['Label']),
        Paragraph("<b>Unit Price</b>", styles['Label']),
        Paragraph("<b>Total</b>", styles['Label']),
    ]]
    
    # Calculate totals
    subtotal = 0
    for item in data['items']:
        qty = float(item['qty'])
        unit_price = float(item['unit_price'])
        total = qty * unit_price
        subtotal += total
        
        table_data.append([
            Paragraph(item['description'], styles['NormalText']),
            Paragraph(f"{qty:.0f}", styles['NormalText']),
            Paragraph(f"{unit_price:,.2f}", styles['NormalText']),
            Paragraph(f"{total:,.2f}", styles['NormalText']),
        ])
    
    # Items table
    items_table = Table(table_data, colWidths=[6.5*cm, 2*cm, 3*cm, 3*cm])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), COLOR_WHITE),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [COLOR_WHITE, COLOR_LIGHT_BG]),
    ]))
    
    story.append(items_table)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # TOTALS SECTION
    # ========================================================================
    
    # Calculate tax and grand total (example: 14% tax)
    tax_rate = 0.14
    tax_amount = subtotal * tax_rate
    grand_total = subtotal + tax_amount
    
    totals_data = [
        ["Subtotal:", f"{subtotal:,.2f}"],
        ["Tax (14%):", f"{tax_amount:,.2f}"],
        ["NET TOTAL:", f"{grand_total:,.2f}"],
    ]
    
    totals_table = Table(totals_data, colWidths=[12*cm, 3.5*cm])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (0, -1), 9),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (1, 0), (1, -1), 9),
        # Highlight NET TOTAL row
        ('BACKGROUND', (0, 2), (-1, 2), COLOR_PRIMARY),
        ('TEXTCOLOR', (0, 2), (-1, 2), COLOR_WHITE),
        ('FONTNAME', (0, 2), (-1, 2), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 2), (-1, 2), 11),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('GRID', (0, 2), (-1, 2), 1, COLOR_PRIMARY),
    ]))
    
    story.append(totals_table)
    story.append(Spacer(1, 8*mm))
    
    # ========================================================================
    # NOTES SECTION
    # ========================================================================
    
    if data.get('notes'):
        notes_title = Paragraph("<b>Notes:</b>", styles['SectionTitle'])
        story.append(notes_title)
        notes_text = Paragraph(data['notes'], styles['NormalText'])
        story.append(notes_text)
        story.append(Spacer(1, 8*mm))
    
    # ========================================================================
    # FOOTER WITH SIGNATURE AREA
    # ========================================================================
    
    story.append(Spacer(1, 8*mm))
    
    footer_data = [
        [
            Paragraph("<b>Prepared by:</b><br/>_______________<br/>Name & Date", 
                     ParagraphStyle(name='Footer', fontName='Helvetica', fontSize=8, alignment=TA_CENTER)),
            Paragraph("<b>Authorized by:</b><br/>_______________<br/>Signature", 
                     ParagraphStyle(name='Footer', fontName='Helvetica', fontSize=8, alignment=TA_CENTER)),
        ]
    ]
    
    footer_table = Table(footer_data, colWidths=[7.5*cm, 7.5*cm])
    footer_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, COLOR_BORDER),
    ]))
    
    story.append(footer_table)
    
    # ========================================================================
    # BUILD PDF WITH WATERMARK
    # ========================================================================
    
    # Create custom page template with watermark
    class WatermarkedPageTemplate(PageTemplate):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
        
        def beforeDrawPage(self, canvas_obj, doc):
            draw_watermark(canvas_obj, doc)
    
    # Build the PDF
    doc.build(story, onFirstPage=draw_watermark, onLaterPages=draw_watermark)
    
    print(f"✓ PDF generated successfully: {output_filename}")
    return output_filename


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    import sys
    
    # Output filename
    output_file = "INV-20251222-00066.pdf"
    
    # Generate the PDF
    create_invoice_pdf(INVOICE_DATA, output_file)
    
    # Verify file was created
    if Path(output_file).exists():
        file_size = Path(output_file).stat().st_size
        print(f"File size: {file_size:,} bytes")
        print(f"Location: {Path(output_file).absolute()}")
    else:
        print("Error: PDF file was not created")
        sys.exit(1)
