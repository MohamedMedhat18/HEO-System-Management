"""
Professional Invoice PDF Generator - Exact Design Match
Based on INV-20251117-0001.pdf design
Modern Professional Template with Enhanced Features
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageTemplate, Frame
from reportlab.graphics.shapes import Drawing
from pathlib import Path
import io


# ============================================================================
# COLORS - EXACT MATCH TO INV-20251117-0001.pdf
# ============================================================================
CORPORATE_BLUE = colors.HexColor("#1E40AF")    # Deep Blue (NET TOTAL)
ACCENT_BLUE = colors.HexColor("#0EA5E9")       # Sky Blue (Headers, Borders)
LIGHT_ACCENT = colors.HexColor("#F0F9FF")      # Light Blue (Notes bg)
LIGHT_GREY = colors.HexColor("#F8FAFC")        # Very light grey (Table alternating)
BORDER_COLOR = colors.HexColor("#E2E8F0")      # Subtle borders
TEXT_PRIMARY = colors.HexColor("#0F172A")      # Dark text
TEXT_SECONDARY = colors.HexColor("#64748B")    # Grey text
WHITE = colors.white


# ============================================================================
# SAMPLE DATA - Ready to use and modify
# ============================================================================
INVOICE_DATA = {
    "company": {
        "name": "EL HEKMA ENGINEERING OFFICE Co.",
        "address": "41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt",
        "phone": "+201026531004 / +201147304880",
        "fax": "+2027932115",
        "email": "info@heomed.com",
        "website": "www.heomed.com",
        "logo_path": "assets/logo.png"  # Optional
    },
    "invoice": {
        "type": "Commercial Invoice",
        "number": "INV-20251117-0001",
        "date": "2025-11-17"
    },
    "client": {
        "name": "Premium Client Ltd.",
        "phone": "+20 123 456 7890",
        "address": "Cairo, Egypt"
    },
    "items": [
        {
            "code": "MED-001",
            "description": "Medical Device - Automatic Blood Pressure Monitor",
            "qty": 50,
            "unit_price": 450.00
        },
        {
            "code": "MED-002",
            "description": "Thermometer Digital 24 Hours Display",
            "qty": 100,
            "unit_price": 85.00
        },
        {
            "code": "ENG-001",
            "description": "Engineering Consulting Services - 40 hours",
            "qty": 40,
            "unit_price": 200.00
        },
        {
            "code": "SUPP-001",
            "description": "Installation and Support Services Package",
            "qty": 2,
            "unit_price": 1500.00
        }
    ],
    "subtotal": 30000.00,
    "discount": 0.00,
    "tax": 4200.00,
    "notes": "Thank you for your business. Payment terms: Net 30 days.",
    "currency": "EGP",
    "seller_name": "Ahmed Hassan",
    "seller_date": "2025-11-17"
}


# ============================================================================
# WATERMARK CLASS
# ============================================================================
class WatermarkedPageTemplate(PageTemplate):
    """Custom page template with El Hekma watermark diagonal"""
    
    def __init__(self, *args, **kwargs):
        PageTemplate.__init__(self, *args, **kwargs)
    
    def beforeDrawPage(self, canvas, doc):
        """Draw watermark before content"""
        canvas.saveState()
        # Modern subtle watermark
        canvas.setFillColor(colors.HexColor("#E8E8E8"))  # Light grey
        canvas.setFont("Helvetica-Bold", 120)
        try:
            canvas.setFillAlpha(0.06)  # very low opacity
        except Exception:
            pass

        # Center and rotate single watermark
        w, h = A4
        canvas.translate(w/2, h/2)
        canvas.rotate(45)
        canvas.drawCentredString(0, 0, "El Hekma")
        
        canvas.restoreState()


# ============================================================================
# STYLE DEFINITIONS
# ============================================================================
def create_styles():
    """Create all paragraph styles"""
    styles = getSampleStyleSheet()
    
    # Title Style - مرئي وواضح جداً
    styles.add(ParagraphStyle(
        'InvoiceTitle',
        fontName='Helvetica-Bold',
        fontSize=24,
        alignment=TA_LEFT,
        textColor=WHITE,
        spaceAfter=0,
        spaceBefore=0,
        leading=26
    ))
    
    # Company Name (Header)
    styles.add(ParagraphStyle(
        'CompanyName',
        fontName='Helvetica-Bold',
        fontSize=13,
        alignment=TA_LEFT,
        textColor=CORPORATE_BLUE,
        spaceAfter=3,
        leading=15
    ))
    
    # Company Detail
    styles.add(ParagraphStyle(
        'CompanyDetail',
        fontName='Helvetica',
        fontSize=8,
        alignment=TA_LEFT,
        textColor=TEXT_SECONDARY,
        spaceAfter=1,
        leading=9
    ))
    
    # Bold Labels
    styles.add(ParagraphStyle(
        'BoldLabel',
        fontName='Helvetica-Bold',
        fontSize=9,
        alignment=TA_LEFT,
        textColor=CORPORATE_BLUE,
        spaceAfter=2
    ))
    
    # Normal Text
    styles.add(ParagraphStyle(
        'NormalText',
        fontName='Helvetica',
        fontSize=9,
        alignment=TA_LEFT,
        textColor=TEXT_PRIMARY,
        leading=11,
        spaceAfter=1
    ))
    
    # Small Text
    styles.add(ParagraphStyle(
        'SmallText',
        fontName='Helvetica',
        fontSize=7,
        alignment=TA_LEFT,
        textColor=TEXT_SECONDARY,
        leading=8,
        spaceAfter=0
    ))
    
    # Table Header
    styles.add(ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=8,
        alignment=TA_CENTER,
        textColor=WHITE
    ))
    
    # Table Cell
    styles.add(ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=8,
        alignment=TA_LEFT,
        textColor=TEXT_PRIMARY
    ))
    
    # Footer
    styles.add(ParagraphStyle(
        'FooterText',
        fontName='Helvetica',
        fontSize=8,
        alignment=TA_CENTER,
        textColor=TEXT_SECONDARY,
        spaceAfter=0,
        spaceBefore=8
    ))
    
    return styles


# ============================================================================
# MAIN PDF GENERATION FUNCTION
# ============================================================================
def create_invoice_pdf(data, output_filename="invoice.pdf"):
    """
    Create professional invoice PDF matching INV-20251117-0001.pdf design
    
    Args:
        data: Dictionary with invoice information
        output_filename: Output PDF filename
    """
    
    # Create PDF document
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=14*mm,
        leftMargin=14*mm,
        topMargin=10*mm,
        bottomMargin=10*mm,
        title="Invoice"
    )
    
    # Add watermarked page template
    frame = Frame(14*mm, 14*mm, 167*mm, 263*mm, id='normal')
    template = WatermarkedPageTemplate('normal', [frame])
    doc.addPageTemplates([template])
    
    story = []
    styles = create_styles()
    
    # Content width for calculations
    content_width = A4[0] - 28*mm  # 167mm
    
    # ========================================================================
    # 1. HEADER SECTION - ADVANCED PROFESSIONAL LAYOUT
    # ========================================================================
    company = data['company']
    
    # Logo (if exists)
    logo_img = None
    logo_path = company.get('logo_path')
    if logo_path and Path(logo_path).exists():
        try:
            logo_img = Image(logo_path, width=28*mm, height=13*mm)
        except:
            pass
    
    # Build company info with professional styling
    comp_name = company['name']
    comp_address = company['address']
    comp_phone = company['phone']
    comp_fax = company['fax']
    comp_email = company['email']
    comp_website = company['website']
    
    # ========== MODERN PREMIUM HEADER (LEFT: LOGO/INFO, RIGHT: INVOICE CARD) ==========
    company_name_style = f"<b style='font-size:14;color:#0F172A'>{comp_name}</b>"
    address_line = f"<font color='#475569' size=7>{comp_address}</font>"
    contact_line = f"<font color='#64748B' size=6.5>Tel: <b>{comp_phone}</b> | Fax: {comp_fax}</font>"
    digital_line = f"<font color='#64748B' size=6.5>Email: <b>{comp_email}</b></font>"

    # Left block: logo + compact company info
    left_block = []
    left_block.append([logo_img if logo_img else Spacer(35*mm, 15*mm), ''])
    left_block.append([Paragraph(company_name_style, styles['CompanyName']), ''])
    left_block.append([Paragraph(address_line, styles['CompanyDetail']), ''])
    left_block.append([Paragraph(contact_line, styles['CompanyDetail']), ''])
    left_block.append([Paragraph(digital_line, styles['CompanyDetail']), ''])
    left_table = Table(left_block, colWidths=[content_width*0.55, content_width*0.45])
    left_table.setStyle(TableStyle([
        ('SPAN', (0,0), (0,0)),
        ('SPAN', (0,1), (0,4)),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))

    # Ensure invoice data available for header card
    invoice = data.get('invoice', {})

    # Right block: invoice meta card (white card with border)
    invoice_card_data = [
        [Paragraph(f"<b>Invoice No.</b>", styles['SmallText']), Paragraph(invoice['number'], styles['NormalText'])],
        [Paragraph(f"<b>Date</b>", styles['SmallText']), Paragraph(invoice['date'], styles['NormalText'])],
        [Paragraph(f"<b>Currency</b>", styles['SmallText']), Paragraph(data.get('currency', ''), styles['NormalText'])],
    ]
    invoice_card = Table(invoice_card_data, colWidths=[30*mm, 40*mm])
    invoice_card.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))

    # Compose header with left info and right invoice card
    header_compose = Table([[left_table, invoice_card]], colWidths=[content_width*0.68, content_width*0.32])
    header_compose.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FFFFFF')),
    ]))

    # Add a subtle top accent line for brand color
    accent_line = Table([[""]], colWidths=[content_width])
    accent_line.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), CORPORATE_BLUE),
        ('HEIGHT', (0,0), (-1,-1), 3),
    ]))

    story.append(accent_line)
    story.append(Spacer(1, 2*mm))
    story.append(header_compose)
    story.append(Spacer(1, 4*mm))
    
    # ========================================================================
    # 2. TITLE BOX - MODERN PREMIUM CORPORATE
    # ========================================================================
    # Create a large left title block and a compact right meta card
    title_main = Table([[Paragraph(data['invoice'].get('type', ''), styles['InvoiceTitle'])]], colWidths=[content_width * 0.72])
    title_main.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), ACCENT_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, -1), WHITE),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
    ]))

    # Right meta card with invoice number/date
    invoice = data.get('invoice', {})
    meta = Table([
        [Paragraph('<b>Invoice</b>', styles['SmallText']), Paragraph(invoice.get('number', ''), styles['NormalText'])],
        [Paragraph('<b>Date</b>', styles['SmallText']), Paragraph(invoice.get('date', ''), styles['NormalText'])],
    ], colWidths=[28*mm, content_width*0.28-28*mm])
    meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('TEXTCOLOR', (0,0), (-1,-1), TEXT_PRIMARY),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))

    # Combine main title and meta card
    title_row = Table([[title_main, meta]], colWidths=[content_width * 0.72, content_width * 0.28])
    title_row.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))

    # subtle shadow line under the title
    shadow = Table([[""]], colWidths=[content_width])
    shadow.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E6EEF6')),
        ('HEIGHT', (0,0), (-1,-1), 3),
    ]))

    story.append(title_row)
    story.append(shadow)
    story.append(Spacer(1, 5*mm))
    
    # ========================================================================
    # 3. CLIENT & INVOICE DETAILS (2-COLUMN LAYOUT)
    # ========================================================================
    invoice = data['invoice']
    client = data['client']
    
    # LEFT COLUMN: BILL TO / CLIENT DETAILS - modern card
    client_card = Table([
        [Paragraph("<b style='color:#1E40AF'>BILL TO / CLIENT DETAILS</b>", styles['BoldLabel'])],
        [Paragraph(f"<b>Name:</b> {client['name']}", styles['NormalText'])],
        [Paragraph(f"<b>Tel:</b> {client['phone']}", styles['NormalText'])],
        [Paragraph(f"<b>Address:</b> {client['address']}", styles['NormalText'])],
    ], colWidths=[content_width * 0.50 - 6*mm])
    client_card.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E6EEF6')),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    
    # RIGHT COLUMN: INVOICE DETAILS - compact card
    invoice_section = Table([
        [Paragraph('<b>Invoice No.</b>', styles['SmallText']), Paragraph(invoice.get('number',''), styles['NormalText'])],
        [Paragraph('<b>Date</b>', styles['SmallText']), Paragraph(invoice.get('date',''), styles['NormalText'])],
        [Paragraph('<b>Currency</b>', styles['SmallText']), Paragraph(data.get('currency',''), styles['NormalText'])],
    ], colWidths=[35*mm, content_width * 0.50 - 35*mm])
    invoice_section.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E6EEF6')),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    
    # COMBINED DETAILS TABLE (Left + Right) - PREMIUM STYLING
    details_table = Table(
        [[client_card, invoice_section]],
        colWidths=[content_width * 0.50, content_width * 0.50]
    )
    details_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFFFFF")),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))

    story.append(details_table)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # 4. ITEMS TABLE (WITH CODE COLUMN)
    # ========================================================================
    items_data = [[
        Paragraph("<b>#</b>", styles['TableHeader']),
        Paragraph("<b>Code</b>", styles['TableHeader']),
        Paragraph("<b>Description</b>", styles['TableHeader']),
        Paragraph("<b>Qty</b>", styles['TableHeader']),
        Paragraph("<b>Unit Price</b>", styles['TableHeader']),
        Paragraph("<b>Total</b>", styles['TableHeader']),
    ]]
    
    subtotal = 0
    for idx, item in enumerate(data['items'], 1):
        qty = float(item['qty'])
        unit_price = float(item['unit_price'])
        total = qty * unit_price
        subtotal += total
        
        code = item.get('code', f'ITEM-{idx}')
        
        items_data.append([
            Paragraph(f"{idx}", styles['TableCell']),
            Paragraph(code, styles['TableCell']),
            Paragraph(item['description'], styles['TableCell']),
            Paragraph(f"{qty:.2f}", styles['TableCell']),
            Paragraph(f"{unit_price:,.2f}", styles['TableCell']),
            Paragraph(f"{total:,.2f}", styles['TableCell']),
        ])
    
    # Calculate column widths dynamically to avoid overflow
    idx_w = 8 * mm
    code_w = 22 * mm
    qty_w = 18 * mm
    unit_w = 26 * mm
    total_w = 30 * mm
    desc_w = content_width - (idx_w + code_w + qty_w + unit_w + total_w)
    if desc_w < 60*mm:
        desc_w = 70*mm
        total_w = content_width - (idx_w + code_w + qty_w + unit_w + desc_w)

    items_table = Table(
        items_data,
        colWidths=[idx_w, code_w, desc_w, qty_w, unit_w, total_w]
    )

    # Table styling: use the same clean, engineering-style grid
    # (box + inner grid, clear alignment) but keep the
    # modern corporate colors from this template.
    items_table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), CORPORATE_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),

        # Full grid/border like clean-engineering
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ('INNERGRID', (0, 0), (-1, -1), 0.3, colors.HexColor("#E2E8F0")),

        # Body rows alignment (engineering style)
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT_GREY]),
        ('ALIGN', (0, 1), (0, -1), 'CENTER'),   # row index
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),     # code
        ('ALIGN', (2, 1), (2, -1), 'LEFT'),     # description
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),   # numeric columns

        # Padding & font size
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('FONTSIZE', (0, 1), (-1, -1), 8.5),
    ]))
    
    story.append(items_table)
    story.append(Spacer(1, 5*mm))
    
    # ========================================================================
    # 5. TOTALS SUMMARY (RIGHT ALIGNED)
    # ========================================================================
    tax = float(data.get('tax', 0))
    discount = float(data.get('discount', 0))
    net_total = subtotal + tax - discount
    
    totals_rows = [
        [Paragraph("<b>TOTALS SUMMARY</b>", styles['BoldLabel']), ""],
        [Paragraph("Subtotal", styles['NormalText']), Paragraph(f"{subtotal:,.2f}", styles['NormalText'])],
        [Paragraph("Discount", styles['NormalText']), Paragraph(f"{discount:,.2f}", styles['NormalText'])],
        [Paragraph("Tax", styles['NormalText']), Paragraph(f"{tax:,.2f}", styles['NormalText'])],
        [Paragraph("<b>NET TOTAL</b>", styles['BoldLabel']), Paragraph(f"<b>{net_total:,.2f}</b>", styles['BoldLabel'])],
    ]
    
    totals_table = Table(totals_rows, colWidths=[45*mm, 40*mm])
    totals_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 2, CORPORATE_BLUE),
        ('BACKGROUND', (0, 0), (-1, 0), CORPORATE_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('SPAN', (0, 0), (-1, 0)),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('TOPPADDING', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('BACKGROUND', (0, 1), (-1, -2), colors.HexColor("#FFFFFF")),
        ('LINEBELOW', (0, 1), (-1, -2), 0.5, colors.HexColor("#E2E8F0")),
        ('ALIGN', (0, 1), (0, -2), 'LEFT'),
        ('ALIGN', (1, 1), (1, -2), 'RIGHT'),
        ('FONTSIZE', (0, 1), (-1, -2), 9),
        ('TOPPADDING', (0, 1), (-1, -2), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -2), 10),
        ('BACKGROUND', (0, -1), (-1, -1), CORPORATE_BLUE),
        ('TEXTCOLOR', (0, -1), (-1, -1), WHITE),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('ALIGN', (0, -1), (0, -1), 'LEFT'),
        ('ALIGN', (1, -1), (1, -1), 'RIGHT'),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.HexColor("#1E40AF")),
        ('TOPPADDING', (0, -1), (-1, -1), 12),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 15),
        ('RIGHTPADDING', (0, 0), (-1, -1), 15),
    ]))
    
    # Right-align the totals box
    totals_wrapper = Table(
        [["", totals_table]],
        colWidths=[content_width - 95*mm, 95*mm]
    )
    totals_wrapper.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    story.append(totals_wrapper)
    story.append(Spacer(1, 6*mm))
    
    # ========================================================================
    # 6. NOTES SECTION
    # ========================================================================
    if data.get('notes'):
        notes_table = Table([
            [Paragraph("<b>Notes</b>", styles['BoldLabel'])],
            [Paragraph(data['notes'], styles['SmallText'])]
        ])
        notes_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
            ('BACKGROUND', (0, 0), (-1, -1), LIGHT_ACCENT),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(notes_table)
        story.append(Spacer(1, 3*mm))
    
    # ========================================================================
    # 7. FOOTER MESSAGE (CORPORATE STYLE)
    # ========================================================================
    story.append(Spacer(1, 2*mm))
    # Main thank-you line
    story.append(Paragraph("Thank you for your business!", styles['FooterText']))
    story.append(Spacer(1, 1*mm))
    # Corporate footer line as requested
    footer_line = "https://heomed.com/  |  © 2024 EL HEKMA Engineering Office"
    story.append(Paragraph(footer_line, styles['SmallText']))
    story.append(Spacer(1, 3*mm))
    
    # ========================================================================
    # 8. SELLER BLOCK
    # ========================================================================
    # Seller block (bottom-right style: THE SELLER + signature + name)
    seller_table = Table([
        [Paragraph("<b>THE SELLER</b>", styles['NormalText']), "", ""],
        [Paragraph("Signature: ____________________", styles['SmallText']), "", ""],
        [Paragraph(f"{data.get('seller_name', '')}", styles['SmallText']), "", ""],
    ], colWidths=[content_width * 0.55, content_width * 0.20, content_width * 0.25])
    
    seller_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 2, CORPORATE_BLUE),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F0F6FC")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('LINEABOVE', (0, 0), (-1, 0), 2, CORPORATE_BLUE),
    ]))
    
    story.append(seller_table)
    
    # ========================================================================
    # BUILD PDF
    # ========================================================================
    doc.build(story)
    
    # Save to file
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    with open(output_filename, 'wb') as f:
        f.write(pdf_bytes)
    
    print(f"✓ PDF generated successfully: {output_filename}")
    return output_filename


# ============================================================================
# MAIN EXECUTION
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
