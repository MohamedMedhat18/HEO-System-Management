"""
Professional PDF Generation Module for HEO System - ENHANCED VERSION
Modern Professional Design with Background & Signature Styles
- Modern Blue (#0D47A1) color palette
- EHO Watermark in background
- Two-column layout (Client/Invoice details)
- Boxed totals summary with prominent NET TOTAL
- Clean spacing and modern typography
- Enhanced signature area with style selection
- Professional corporate appearance
"""

from __future__ import annotations

import io
from typing import Any, Dict, List
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageTemplate, Frame
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, String, Rect
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage

import arabic_reshaper
from bidi.algorithm import get_display
from heo import db as heo_db


# ============================================================================
# PROFESSIONAL COLOR PALETTE - International Corporate Standards
# ============================================================================
# Minimal, clean color scheme suitable for engineering/corporate documents
# Follows international invoice design best practices

# Primary colors - Professional navy blue for corporate identity
CORPORATE_NAVY = colors.HexColor("#1a365d")      # Deep navy - main brand color
CORPORATE_BLUE = colors.HexColor("#2c5282")      # Professional blue - headers

# Accent colors - Subtle and professional
ACCENT_BLUE = colors.HexColor("#4299e1")         # Light blue - accents only
TABLE_HEADER_BG = colors.HexColor("#2d3748")     # Dark gray-blue for table headers

# Neutral colors - Clean and minimal
WHITE = colors.white                              # Pure white background
LIGHT_GREY = colors.HexColor("#f7fafc")          # Very light gray - alternating rows
BORDER_LIGHT = colors.HexColor("#e2e8f0")        # Light borders
BORDER_DARK = colors.HexColor("#cbd5e0")         # Darker borders for emphasis

# Text colors - Clear hierarchy
TEXT_PRIMARY = colors.HexColor("#1a202c")        # Almost black - main text
TEXT_SECONDARY = colors.HexColor("#4a5568")      # Medium gray - secondary text
TEXT_MUTED = colors.HexColor("#718096")          # Light gray - labels


def _try_register_arabic_font() -> str:
    """
    Register Arabic font if available in assets/fonts/
    Returns the registered font name or fallback to Helvetica
    """
    fonts_dir = Path("assets/fonts")
    candidates = [
        fonts_dir / "Tajawal-Regular.ttf",
        fonts_dir / "Amiri-Regular.ttf",
        fonts_dir / "Arabic-font.ttf",
    ]
    for font_file in candidates:
        if font_file.exists():
            try:
                pdfmetrics.registerFont(TTFont("HEO_ARABIC", str(font_file)))
                return "HEO_ARABIC"
            except Exception:
                continue
    return "Helvetica"


def reshape_arabic(text: str) -> str:
    """
    Reshape Arabic text for proper right-to-left PDF display
    """
    if not text:
        return ""
    try:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text


class InvoiceTemplate(PageTemplate):
    """
    Custom page template with company logo as watermark
    
    Design Decision: Logo placed on RIGHT side as subtle watermark behind company info
    - Low opacity (15%) to not distract from content
    - Positioned in top-right area where company info appears
    - Maintains professional, clean appearance
    """
    
    def __init__(self, *args, logo_path=None, **kwargs):
        PageTemplate.__init__(self, *args, **kwargs)
        self.logo_path = logo_path
    
    def beforeDrawPage(self, canvas, doc):
        """
        Add logo watermark on right side before drawing content
        
        Layout Decision: Watermark behind company info area (top-right)
        - Positioned at x=140mm (right side of page)
        - y=240mm (top area where company info displays)
        - Size: 60mm width to fit nicely in right margin area
        - Opacity: 0.15 for subtle, non-intrusive effect
        """
        canvas.saveState()
        
        # Add logo watermark on right side if available
        if self.logo_path and Path(self.logo_path).exists():
            try:
                # Position: Top-right area behind company information
                x_position = 140 * mm  # Right side of page
                y_position = 240 * mm  # Top area
                logo_width = 60 * mm   # Appropriate size for watermark
                logo_height = 30 * mm  # Maintain aspect ratio
                
                # Draw logo with low opacity as watermark
                canvas.setFillAlpha(0.15)  # 15% opacity - very subtle
                canvas.drawImage(
                    self.logo_path,
                    x_position,
                    y_position,
                    width=logo_width,
                    height=logo_height,
                    preserveAspectRatio=True,
                    mask='auto'
                )
            except Exception:
                pass  # Silently fail if logo can't be loaded
        
        canvas.restoreState()


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    """
    Generate Professional International-Standard Invoice/Quotation PDF
    
    Design Philosophy:
    ==================
    - Clean, minimal aesthetic following international invoice standards
    - Clear visual hierarchy with consistent typography
    - Professional spacing and alignment throughout
    - Subtle logo watermark on right side behind company info
    - Print-friendly design with proper margins
    - Suitable for engineering/corporate international clients
    
    Layout Structure:
    =================
    1. Company Header (right-aligned with logo watermark behind)
    2. Document Title (Invoice/Quotation)
    3. Two-column info section (Client | Invoice Details)
    4. Itemized table with professional styling
    5. Summary/Totals section (right-aligned)
    6. Footer with signature and notes
    
    Typography Hierarchy:
    ====================
    - Headers: Bold, larger size (12-14pt)
    - Body text: Regular, 9-10pt
    - Labels: Medium weight, 8-9pt
    - Fine print: Regular, 7-8pt
    """
    buffer = io.BytesIO()

    # ============================================================================
    # DOCUMENT SETUP - Professional margins for international standard
    # ============================================================================
    # A4 size (210mm x 297mm) with balanced margins
    # Top/Bottom: 15mm - adequate white space
    # Left/Right: 15mm - symmetric layout
    
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    # Get logo path for watermark
    logo_path = settings.get("logo_path", "assets/logo.png")
    
    # ============================================================================
    # PAGE TEMPLATE - With logo watermark on right side
    # ============================================================================
    # Custom template that draws logo watermark before content
    frame = Frame(
        15 * mm,          # Left margin
        15 * mm,          # Bottom margin
        180 * mm,         # Width (A4 width - margins)
        267 * mm,         # Height (A4 height - margins)
        id='normal',
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0
    )
    
    template = InvoiceTemplate('normal', [frame], logo_path=logo_path)
    doc.addPageTemplates([template])

    class LocalPageTemplate(PageTemplate):
        def __init__(self, *args, **kwargs):
            PageTemplate.__init__(self, *args, **kwargs)

        def beforeDrawPage(self, canvas, doc):
            """Draw watermark across entire page diagonally"""
            canvas.saveState()
            
            # Set light gray color for watermark
            canvas.setFillColor(colors.HexColor("#E8E8E8"))
            canvas.setFont("Helvetica-Bold", 160)
            canvas.setFillAlpha(0.12)
            
            # Translate to center of page and rotate 45 degrees
            canvas.translate(105 * mm, 148.5 * mm)
            canvas.rotate(45)
            
            # Create diagonal grid pattern across entire page
            spacing = 280
            for row in range(-2, 3):
                for col in range(-2, 3):
                    x = col * spacing
                    y = row * spacing
                    canvas.drawString(x, y, "El Hekma")
            
            canvas.restoreState()

    
    story: List[Any] = []

    # ============================================================================
    # LANGUAGE AND FONT SETUP
    # ============================================================================
    language = invoice.get("language", "English")
    is_arabic = language.lower().startswith("arab")

    base_font = "Helvetica"
    bold_font = "Helvetica-Bold"
    arabic_font = _try_register_arabic_font()
    font_name = arabic_font if is_arabic else base_font
    font_bold = arabic_font if is_arabic else bold_font

    # Get ReportLab base styles
    styles = getSampleStyleSheet()
    align = TA_RIGHT if is_arabic else TA_LEFT

    # ============================================================================
    # PROFESSIONAL TYPOGRAPHY SYSTEM
    # ============================================================================
    # Consistent font hierarchy following international document standards
    # Clear differentiation between heading levels and content types
    
    # Document Title Style - Large, prominent
    doc_title_style = ParagraphStyle(
        "DocumentTitle",
        parent=styles["Heading1"],
        fontName=font_bold,
        fontSize=16,           # Professional size - not too large
        alignment=TA_LEFT,
        textColor=CORPORATE_NAVY,
        spaceAfter=8,
        spaceBefore=0,
        leading=18,
    )
    
    # Section Header Style - Medium emphasis
    section_header_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontName=font_bold,
        fontSize=11,
        alignment=TA_LEFT,
        textColor=CORPORATE_BLUE,
        spaceAfter=4,
        spaceBefore=8,
        leading=13,
    )
    
    # Company Name Style - Bold and prominent
    company_name_style = ParagraphStyle(
        "CompanyName",
        parent=styles["Normal"],
        fontName=font_bold,
        fontSize=13,
        alignment=TA_RIGHT,     # Right-aligned for logo watermark behind
        textColor=CORPORATE_NAVY,
        spaceAfter=3,
        leading=15,
    )
    
    # Body Text Style - Main content
    body_text_style = ParagraphStyle(
        "BodyText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9.5,
        alignment=align,
        textColor=TEXT_PRIMARY,
        leading=12,
        spaceAfter=2,
    )
    
    # Label Style - For form labels
    label_style = ParagraphStyle(
        "Label",
        parent=styles["Normal"],
        fontName=font_bold,
        fontSize=9,
        alignment=align,
        textColor=TEXT_SECONDARY,
        leading=11,
    )
    
    # Value Style - For form values
    value_style = ParagraphStyle(
        "Value",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9.5,
        alignment=align,
        textColor=TEXT_PRIMARY,
        leading=11,
    )
    
    # Small Text Style - For fine print
    small_text_style = ParagraphStyle(
        "SmallText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=8,
        alignment=align,
        textColor=TEXT_MUTED,
        leading=10,
    )

    # Normal text - Clean readability
    normal_style = ParagraphStyle(
        "NormalText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        alignment=align,
        leading=11,
        textColor=TEXT_PRIMARY,
        spaceAfter=1,
    )

    # Bold labels - Corporate Blue emphasis
    bold_style = ParagraphStyle(
        "BoldLabel",
        parent=styles["Normal"],
        fontName=font_bold,
        fontSize=9,
        alignment=align,
        leading=12,
        textColor=CORPORATE_BLUE,
        spaceAfter=0.5,
    )
    
    # Small text for secondary info
    small_style = ParagraphStyle(
        "SmallText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=8,
        alignment=align,
        leading=9,
        textColor=TEXT_SECONDARY,
        spaceAfter=0.5,
    )

    # Footer - Professional and subtle
    footer_style = ParagraphStyle(
        "FooterText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        alignment=TA_CENTER,
        textColor=TEXT_SECONDARY,
        spaceAfter=0,
        spaceBefore=10,
    )

    # Helper for Arabic text
    def maybe_ar(text: str) -> str:
        return reshape_arabic(str(text)) if is_arabic else str(text)

    # ============================================================================
    # COMPANY HEADER - Professional Right-Aligned Layout
    # ============================================================================
    # Design Decision: Company info right-aligned to work with logo watermark
    # Logo watermark appears behind this section (top-right of page)
    # Clean, minimal design following international standards
    
    company_name = settings.get("company_name", "Company Name")
    company_address = settings.get("company_address", "")
    company_phone = settings.get("company_phone", "")
    company_email = settings.get("company_email", "")
    company_website = settings.get("company_website", "")
    company_tax_id = settings.get("company_tax_id", "")

    # Build company information paragraphs
    company_info = []
    company_info.append(Paragraph(maybe_ar(company_name), company_name_style))
    
    if company_website:
        company_info.append(Paragraph(f"<font size=8>{company_website}</font>", small_text_style))
    if company_email:
        company_info.append(Paragraph(f"<font size=8>{company_email}</font>", small_text_style))
    if company_phone:
        company_info.append(Paragraph(f"<font size=8>{company_phone}</font>", small_text_style))
    if company_address:
        company_info.append(Paragraph(f"<font size=8>{company_address}</font>", small_text_style))
    
    # Create company header table
    # Single row, right-aligned to work with logo watermark on right
    company_header = Table([[company_info]], colWidths=[180 * mm])
    company_header.setStyle(
        TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("LINEBELOW", (0, 0), (-1, -1), 1, BORDER_DARK),  # Professional separator line
        ])
    )
    
    story.append(company_header)
    story.append(Spacer(1, 10))

    # ============================================================================
    # DOCUMENT TITLE - Invoice/Quotation Type
    # ============================================================================
    # DOCUMENT TITLE - Clean, Left-Aligned Professional Style
    # ============================================================================
    # Clean, left-aligned title following international document standards
    
    invoice_type = invoice.get("invoice_type", "Quotation Request")
    title_text = maybe_ar(invoice_type)
    
    title_para = Paragraph(title_text.upper(), doc_title_style)
    story.append(title_para)
    story.append(Spacer(1, 12))
    
    # ============================================================================
    # TWO-COLUMN INFO SECTION - Client Details | Invoice Details
    # ============================================================================
    # International standard: Two-column layout
    # Left: Client/Billing information
    # Right: Invoice reference details (number, date, currency)
    # Clear separation with proper spacing
    
    invoice_number = invoice.get("invoice_number", "")
    created_at = invoice.get("created_at", "")
    currency = invoice.get("currency", "USD")
    client_name = invoice.get("client_name", "")
    client_phone = invoice.get("client_phone", "")
    client_address = invoice.get("client_address", "")

    # --- LEFT COLUMN: Client Information ---
    client_label = "Client ref:" if not is_arabic else reshape_arabic("العميل:")
    
    client_data = []
    if client_name:
        client_data.append(Paragraph(f"<b>{client_label}</b>", label_style))
        client_data.append(Paragraph(maybe_ar(client_name), value_style))
        client_data.append(Spacer(1, 2))
    
    if client_phone:
        client_data.append(Paragraph(f"<font size=8>Tel: {client_phone}</font>", small_text_style))
        client_data.append(Spacer(1, 1))
    
    if client_address:
        client_data.append(Paragraph(f"<font size=8>{maybe_ar(client_address)}</font>", small_text_style))
    
    # --- RIGHT COLUMN: Invoice Details ---
    invoice_data = []
    
    if is_arabic:
        inv_fields = [
            (reshape_arabic("التاريخ:"), created_at),
            (reshape_arabic("رقم المرجع:"), invoice_number),
            (reshape_arabic("العملة:"), currency),
        ]
    else:
        inv_fields = [
            ("Date:", created_at),
            ("Ref. No.:", invoice_number),
            ("Currency:", currency),
        ]
    
    for lbl, val in inv_fields:
        invoice_data.append(Paragraph(f"<b>{lbl}</b> {val}", value_style))
        invoice_data.append(Spacer(1, 2))
    
    # Create two-column table
    # 70% width for client, 30% for invoice details
    info_table = Table(
        [[client_data, invoice_data]],
        colWidths=[110 * mm, 70 * mm]
    )
    
    info_table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (0, 0), "LEFT"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    
    story.append(info_table)
    story.append(Spacer(1, 10))
    story.append(info_table)
    story.append(Spacer(1, 10))

    # ============================================================================
    # ITEMS TABLE - Professional International Standard
    # ============================================================================
    # Design Decision: 6-column layout for complete item details
    # #, Code, Description, Quantity, Unit Price, Total Price
    # Clean typography, subtle alternating rows, professional borders
    
    # Build table headers
    if is_arabic:
        headers = ["#", "الرمز", "الوصف", "الكمية", "سعر الوحدة", "الإجمالي"]
        headers = [reshape_arabic(h) if h != "#" else h for h in headers]
    else:
        headers = ["#", "Code", "Description", "Quantity", "Unit Price", "Total Price"]

    table_data: List[List[Any]] = [headers]

    # Build item rows with sequential numbering
    for idx, it in enumerate(items, start=1):
        code = it.get("code", "")
        desc = it.get("description", "")
        qty = it.get("quantity", 0)
        unit_price = it.get("unit_price", 0)
        total_line = qty * unit_price

        row = [
            str(idx),                              # Sequential number
            maybe_ar(str(code)),                   # Item code
            maybe_ar(desc),                        # Description
            f"{qty:.2f}",                          # Quantity (2 decimals)
            f"{unit_price:.2f}",                  # Unit price
            f"{total_line:.2f}",                  # Total
        ]
        table_data.append(row)

    # Column widths optimized for A4 page
    # #(8mm), Code(15mm), Description(80mm), Qty(20mm), Unit Price(25mm), Total(32mm)
    col_widths = [8 * mm, 15 * mm, 80 * mm, 20 * mm, 25 * mm, 32 * mm]
    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)

    # Professional table styling
    items_table.setStyle(
        TableStyle([
            # Header row - Professional dark background
            ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), font_bold),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("ALIGN", (0, 0), (0, 0), "CENTER"),   # # column
            ("ALIGN", (1, 0), (1, 0), "CENTER"),   # Code
            ("ALIGN", (2, 0), (2, 0), "LEFT"),     # Description
            ("ALIGN", (3, 0), (3, 0), "CENTER"),   # Quantity
            ("ALIGN", (4, 0), (4, 0), "RIGHT"),    # Unit Price
            ("ALIGN", (5, 0), (5, 0), "RIGHT"),    # Total
            
            # Table structure
            ("BOX", (0, 0), (-1, -1), 1, BORDER_DARK),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            
            # Alternating row colors for readability
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GREY]),
            
            # Body rows styling
            ("FONTNAME", (0, 1), (-1, -1), font_name),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("TEXTCOLOR", (0, 1), (-1, -1), TEXT_PRIMARY),
            
            # Column alignments
            ("ALIGN", (0, 1), (0, -1), "CENTER"),  # # column
            ("ALIGN", (1, 1), (1, -1), "CENTER"),  # Code
            ("ALIGN", (2, 1), (2, -1), "LEFT"),    # Description
            ("ALIGN", (3, 1), (3, -1), "CENTER"),  # Quantity
            ("ALIGN", (4, 1), (4, -1), "RIGHT"),   # Unit Price
            ("ALIGN", (5, 1), (5, -1), "RIGHT"),   # Total
            
            # Padding for comfortable reading
            ("TOPPADDING", (0, 0), (-1, 0), 8),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
            ("TOPPADDING", (0, 1), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ])
    )

    story.append(items_table)
    story.append(Spacer(1, 15))

    # ============================================================================
    # TOTALS SUMMARY - Right-Aligned Professional Layout
    # ============================================================================
    # International standard: Totals section right-aligned
    # Clear hierarchy with NET TOTAL emphasized
    # Clean typography, proper spacing
    
    subtotal = float(invoice.get("subtotal", 0))
    discount_pct = float(invoice.get("discount", 0))
    tax_pct = float(invoice.get("tax", 0))
    total = float(invoice.get("total", 0))
    currency_label = currency if currency else "USD"

    # Calculate amounts
    tax_amount = subtotal * (tax_pct / 100) if tax_pct > 0 else 0
    disc_amount = subtotal * (discount_pct / 100) if discount_pct > 0 else 0

    # Build totals rows
    if is_arabic:
        totals_rows = [
            [reshape_arabic("المجموع الفرعي"), f"{subtotal:.2f} {currency_label}"],
            [reshape_arabic(f"الضريبة ({tax_pct:.1f}%)"), f"{tax_amount:.2f} {currency_label}"],
            [reshape_arabic(f"الخصم ({discount_pct:.1f}%)"), f"{disc_amount:.2f} {currency_label}"],
        ]
        net_row = [reshape_arabic("الإجمالي النهائي:"), f"{total:.2f} {currency_label}"]
    else:
        totals_rows = [
            ["Sub-Total", f"{subtotal:.2f} {currency_label}"],
            [f"Sales ({tax_pct:.1f}%)", f"{tax_amount:.2f} {currency_label}"],
            [f"Discount ({discount_pct:.1f}%)", f"{disc_amount:.2f} {currency_label}"],
        ]
        net_row = ["NET TOTAL:", f"{total:.2f} {currency_label}"]

    totals_rows.append(net_row)
    
    # Create totals table (right-aligned)
    totals_table = Table(totals_rows, colWidths=[50 * mm, 45 * mm])
    
    totals_table.setStyle(
        TableStyle([
            # Regular rows (subtotal, tax, discount)
            ("FONTNAME", (0, 0), (-1, -3), font_name),
            ("FONTSIZE", (0, 0), (-1, -3), 9),
            ("TEXTCOLOR", (0, 0), (-1, -3), TEXT_PRIMARY),
            ("ALIGN", (0, 0), (0, -3), "LEFT"),
            ("ALIGN", (1, 0), (1, -3), "RIGHT"),
            ("LINEBELOW", (0, 0), (-1, -3), 0.5, BORDER_LIGHT),
            ("TOPPADDING", (0, 0), (-1, -3), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -3), 5),
            
            # NET TOTAL row - emphasized
            ("BACKGROUND", (0, -1), (-1, -1), CORPORATE_NAVY),
            ("TEXTCOLOR", (0, -1), (-1, -1), WHITE),
            ("FONTNAME", (0, -1), (-1, -1), font_bold),
            ("FONTSIZE", (0, -1), (-1, -1), 10),
            ("ALIGN", (0, -1), (0, -1), "LEFT"),
            ("ALIGN", (1, -1), (1, -1), "RIGHT"),
            ("TOPPADDING", (0, -1), (-1, -1), 10),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
            
            # Overall padding
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )
    
    # Wrapper to position totals on right side
    # Use spacer on left to push totals to right
    totals_wrapper = Table([["", totals_table]], colWidths=[85 * mm, 95 * mm])
    totals_wrapper.setStyle(
        TableStyle([
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    
    story.append(totals_wrapper)
    story.append(Spacer(1, 20))

    # === NOTES SECTION ===
    notes = invoice.get("notes", "")
    if notes:
        notes_title = "Notes" if not is_arabic else reshape_arabic("ملاحظات")
        
        notes_content = [
            [Paragraph(f"<b>{notes_title}</b>", bold_style)],
            [Paragraph(maybe_ar(notes), small_style)],
        ]
        
        notes_table = Table(notes_content, colWidths=[170 * mm])
        notes_table.setStyle(
            TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 1, BORDER_COLOR),
                    ("BACKGROUND", (0, 0), (-1, -1), LIGHT_ACCENT),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ]
            )
        )
        
        story.append(notes_table)
        story.append(Spacer(1, 15))

    # ============================================================================
    # SIGNATURE SECTION - Professional Layout
    # ============================================================================
    # International standard: Signature area at bottom
    # Clean design with proper spacing for manual signature
    # Company name below signature line
    
    company_name_for_sig = settings.get("company_name", "Company Name")
    
    if is_arabic:
        sig_label = reshape_arabic("البائع")
        company_label = reshape_arabic(company_name_for_sig)
        sig_line_label = reshape_arabic("التوقيع: _______________________")
        date_label = reshape_arabic(f"التاريخ: {created_at.split()[0] if created_at else ''}")
    else:
        sig_label = "THE SELLER"
        company_label = maybe_ar(company_name_for_sig)
        sig_line_label = "Signature: _______________________"
        date_label = f"Date: {created_at.split()[0] if created_at else ''}"
    
    # Build signature section
    sig_content = [
        [Paragraph(f"<b>{sig_label}</b>", section_header_style)],
        [Paragraph(company_label, body_text_style)],
        [Spacer(1, 8)],
        [Paragraph(sig_line_label, body_text_style)],
        [Paragraph(date_label, body_text_style)],
    ]
    
    sig_table = Table(sig_content, colWidths=[90 * mm])
    sig_table.setStyle(
        TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ])
    )
    
    story.append(Spacer(1, 15))
    story.append(sig_table)
    story.append(Spacer(1, 10))
    
    # ============================================================================
    # FOOTER - Document Information
    # ============================================================================
    # Professional footer with system info
    
    if is_arabic:
        footer_msg = reshape_arabic("هذه فاتورة إلكترونية. مدعومة من نظام HEO.")
    else:
        footer_msg = "This is an electronic invoice. Powered by HEO System."
    
    footer_para = Paragraph(
        f'<font size=7 color="#{TEXT_MUTED.hexval()}">{footer_msg}</font>',
        small_text_style
    )
    
    footer_table = Table([[footer_para]], colWidths=[180 * mm])
    footer_table.setStyle(
        TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("LINEABOVE", (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
        ])
    )
    
    story.append(footer_table)

    # Build PDF
    doc.build(story)
    
    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
