"""
Professional TAX INVOICE Template - Global Engineering Style
EL HEKMA ENGINEERING OFFICE Co.

Design Features:
- Clean business-like layout (Black/White/Dark Blue only)
- Clear borders and subtle header shading
- Professional table format: #, Code, Description, Qty, Unit Price, Subtotal
- Currency: EGP clearly displayed
- Organized totals section (Sub-total, Sales Tax, Discount, Net Total)
- Official signature and stamp area
- Mimics international engineering invoices
"""

from __future__ import annotations

import io
from typing import Any, Dict, List
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import arabic_reshaper
from bidi.algorithm import get_display


# Professional Global Engineering Color Scheme
DARK_BLUE = colors.HexColor("#1a3a52")      # Dark blue for headers
BLACK = colors.black                         # Pure black for text
GREY_HEADER = colors.HexColor("#e8eef2")    # Subtle grey header shading
GREY_BORDER = colors.HexColor("#b0b0b0")    # Clean grey borders
WHITE = colors.white                         # Pure white background
TEXT_GREY = colors.HexColor("#333333")      # Dark grey for body text


def _try_register_arabic_font() -> str:
    """Register Arabic font if available"""
    fonts_dir = Path("assets/fonts")
    candidates = [
        fonts_dir / "Tajawal-Regular.ttf",
        fonts_dir / "Amiri-Regular.ttf",
        fonts_dir / "Arabic-font.ttf",
    ]
    for f in candidates:
        if f.exists():
            try:
                pdfmetrics.registerFont(TTFont("HEO_ARABIC", str(f)))
                return "HEO_ARABIC"
            except:
                pass
    return "Helvetica"


def reshape_arabic(text: str) -> str:
    """Reshape Arabic text for proper PDF display"""
    if not text:
        return ""
    try:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except:
        return text


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    """
    Generate professional TAX INVOICE - Global Engineering Style
    
    Layout:
    - Header: Logo + Company info + Website (Top)
    - Invoice Details: Reference#, Date, Currency (Top Right Box)
    - Client Info: Bill To section (Left side)
    - Table: # | Code | Description | Qty | Unit Price | Subtotal
    - Totals: Sub-total, Sales Tax, Discount, Net Total (Right aligned)
    - Footer: Signature & Stamp area
    """
    buffer = io.BytesIO()
    
    # A4 page with professional margins
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=20 * mm,
    )
    
    story: List[Any] = []
    
    # Language and font setup
    language = invoice.get("language", "English")
    is_arabic = language.lower().startswith("arab")
    
    base_font = "Helvetica"
    bold_font = "Helvetica-Bold"
    arabic_font = _try_register_arabic_font()
    font_name = arabic_font if is_arabic else base_font
    font_bold = arabic_font if is_arabic else bold_font
    
    styles = getSampleStyleSheet()
    align = TA_RIGHT if is_arabic else TA_LEFT
    
    # Style definitions
    company_name_style = ParagraphStyle(
        "CompanyName",
        parent=styles["Heading1"],
        fontName=bold_font,
        fontSize=16,
        alignment=TA_LEFT,
        textColor=DARK_BLUE,
        leading=20,
        spaceAfter=2,
    )
    
    company_info_style = ParagraphStyle(
        "CompanyInfo",
        parent=styles["Normal"],
        fontName=base_font,
        fontSize=9,
        alignment=TA_LEFT,
        textColor=TEXT_GREY,
        leading=12,
    )
    
    title_style = ParagraphStyle(
        "TaxInvoiceTitle",
        parent=styles["Heading1"],
        fontName=bold_font,
        fontSize=18,
        alignment=TA_CENTER,
        textColor=DARK_BLUE,
        leading=22,
        spaceAfter=10,
        spaceBefore=5,
    )
    
    normal_style = ParagraphStyle(
        "Normal",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        alignment=align,
        leading=12,
        textColor=TEXT_GREY,
    )
    
    bold_style = ParagraphStyle(
        "Bold",
        parent=styles["Normal"],
        fontName=font_bold,
        fontSize=9,
        alignment=align,
        leading=12,
        textColor=BLACK,
    )
    
    small_style = ParagraphStyle(
        "Small",
        parent=styles["Normal"],
        fontName=base_font,
        fontSize=8,
        alignment=align,
        leading=11,
        textColor=TEXT_GREY,
    )
    
    def maybe_ar(text: str) -> str:
        return reshape_arabic(str(text)) if is_arabic else str(text)
    
    # === HEADER SECTION ===
    # Company logo and info
    logo_path = settings.get("logo_path") or "assets/logo.png"
    company_name = settings.get("company_name", "EL HEKMA ENGINEERING OFFICE Co.")
    company_address = settings.get("company_address", "")
    company_phone = settings.get("company_phone", "")
    company_website = settings.get("company_website", "www.elhekma.com")
    company_tax_id = settings.get("company_tax_id", "")
    
    # Logo (left side)
    logo_cell = []
    logo_file = Path(logo_path)
    if logo_file.exists():
        try:
            logo_img = Image(str(logo_file), width=35 * mm, height=22 * mm)
            logo_cell.append(logo_img)
        except:
            pass
    
    # Company details (middle)
    company_details = []
    company_details.append(Paragraph(f"<b>{maybe_ar(company_name)}</b>", company_name_style))
    if company_address:
        company_details.append(Paragraph(maybe_ar(company_address), company_info_style))
    if company_phone:
        company_details.append(Paragraph(f"Tel: {company_phone}", company_info_style))
    if company_website:
        company_details.append(Paragraph(f"Web: {company_website}", company_info_style))
    if company_tax_id:
        company_details.append(Paragraph(f"Tax ID: {company_tax_id}", company_info_style))
    
    # Invoice reference box (right side)
    invoice_number = invoice.get("invoice_number", "")
    created_at = invoice.get("created_at", "")
    currency = invoice.get("currency", "EGP")
    
    ref_box_data = [
        [Paragraph("<b>Invoice No.</b>", bold_style), Paragraph(invoice_number, normal_style)],
        [Paragraph("<b>Date</b>", bold_style), Paragraph(created_at, normal_style)],
        [Paragraph("<b>Currency</b>", bold_style), Paragraph(currency, bold_style)],
    ]
    
    ref_table = Table(ref_box_data, colWidths=[28 * mm, 27 * mm])
    ref_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, GREY_BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, GREY_BORDER),
            ("BACKGROUND", (0, 0), (0, -1), GREY_HEADER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    
    # Combine header row
    header_row = [[logo_cell, company_details, ref_table]]
    header_table = Table(header_row, colWidths=[40 * mm, 75 * mm, 55 * mm])
    header_table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (0, 0), "LEFT"),
            ("ALIGN", (1, 0), (1, 0), "LEFT"),
            ("ALIGN", (2, 0), (2, 0), "RIGHT"),
        ])
    )
    
    story.append(header_table)
    story.append(Spacer(1, 10))
    
    # Horizontal line separator
    line_data = [[""]]
    line_table = Table(line_data, colWidths=[170 * mm])
    line_table.setStyle(
        TableStyle([
            ("LINEABOVE", (0, 0), (-1, 0), 1.5, DARK_BLUE),
        ])
    )
    story.append(line_table)
    story.append(Spacer(1, 8))
    
    # === TAX INVOICE TITLE ===
    title_text = "TAX INVOICE" if not is_arabic else reshape_arabic("فاتورة ضريبية")
    story.append(Paragraph(title_text, title_style))
    story.append(Spacer(1, 10))
    
    # === CLIENT INFO SECTION ===
    client_name = invoice.get("client_name", "[Client Name]")
    client_phone = invoice.get("client_phone", "")
    client_address = invoice.get("client_address", "")
    
    bill_to_title = "BILL TO:" if not is_arabic else reshape_arabic("العميل:")
    client_info_data = [[Paragraph(f"<b>{bill_to_title}</b>", bold_style)]]
    client_info_data.append([Paragraph(maybe_ar(client_name), normal_style)])
    if client_phone:
        client_info_data.append([Paragraph(maybe_ar(client_phone), normal_style)])
    if client_address:
        client_info_data.append([Paragraph(maybe_ar(client_address), normal_style)])
    
    client_table = Table(client_info_data, colWidths=[170 * mm])
    client_table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ])
    )
    
    story.append(client_table)
    story.append(Spacer(1, 12))
    
    # === ITEMS TABLE ===
    # Headers: # | Code | Description | Qty | Unit Price | Subtotal
    if is_arabic:
        headers = ["#", reshape_arabic("الكود"), reshape_arabic("الوصف"), 
                   reshape_arabic("الكمية"), reshape_arabic("سعر الوحدة"), reshape_arabic("الإجمالي")]
    else:
        headers = ["#", "Code", "Description", "Qty", "Unit Price", "Subtotal"]
    
    table_data: List[List[Any]] = [headers]
    
    # Add items
    for idx, item in enumerate(items, start=1):
        code = item.get("code", "")
        desc = item.get("description", "")
        qty = item.get("quantity", 0)
        unit_price = item.get("unit_price", 0)
        subtotal = qty * unit_price
        
        row = [
            str(idx),
            maybe_ar(code) if code else "-",
            maybe_ar(desc),
            f"{qty:.2f}",
            f"{unit_price:.2f}",
            f"{subtotal:.2f}",
        ]
        table_data.append(row)
    
    # Column widths: # | Code | Description | Qty | Unit Price | Subtotal
    col_widths = [10 * mm, 20 * mm, 70 * mm, 20 * mm, 25 * mm, 25 * mm]
    
    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(
        TableStyle([
            # Header row
            ("BACKGROUND", (0, 0), (-1, 0), GREY_HEADER),
            ("TEXTCOLOR", (0, 0), (-1, 0), BLACK),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), bold_font),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
            ("TOPPADDING", (0, 0), (-1, 0), 10),
            
            # Borders
            ("BOX", (0, 0), (-1, -1), 1.5, GREY_BORDER),
            ("LINEBELOW", (0, 0), (-1, 0), 1.5, GREY_BORDER),
            ("INNERGRID", (0, 1), (-1, -1), 0.5, GREY_BORDER),
            
            # Body rows
            ("FONTNAME", (0, 1), (-1, -1), font_name),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("TEXTCOLOR", (0, 1), (-1, -1), TEXT_GREY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            
            # Column alignments
            ("ALIGN", (0, 0), (0, -1), "CENTER"),  # #
            ("ALIGN", (1, 1), (1, -1), "LEFT"),    # Code
            ("ALIGN", (2, 1), (2, -1), "LEFT"),    # Description
            ("ALIGN", (3, 1), (-1, -1), "RIGHT"),  # Qty, Unit Price, Subtotal
            
            # Padding
            ("TOPPADDING", (0, 1), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 1), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    
    story.append(items_table)
    story.append(Spacer(1, 15))
    
    # === TOTALS SECTION ===
    subtotal = float(invoice.get("subtotal", 0))
    tax = float(invoice.get("tax", 0))
    discount = float(invoice.get("discount", 0))
    total = float(invoice.get("total", 0))
    
    if is_arabic:
        labels = [
            reshape_arabic("الإجمالي الفرعي"),
            reshape_arabic("ضريبة المبيعات"),
            reshape_arabic("الخصم"),
            reshape_arabic("الإجمالي الصافي"),
        ]
    else:
        labels = ["Sub-total", "Sales Tax", "Discount", "Net Total"]
    
    totals_data = [
        [Paragraph(f"<b>{labels[0]}</b>", bold_style), Paragraph(f"{subtotal:.2f} EGP", normal_style)],
        [Paragraph(f"<b>{labels[1]}</b>", bold_style), Paragraph(f"{tax:.2f} EGP", normal_style)],
        [Paragraph(f"<b>{labels[2]}</b>", bold_style), Paragraph(f"{discount:.2f} EGP", normal_style)],
        [Paragraph(f"<b>{labels[3]}</b>", bold_style), Paragraph(f"<b>{total:.2f} EGP</b>", bold_style)],
    ]
    
    totals_table = Table(totals_data, colWidths=[35 * mm, 35 * mm])
    totals_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 1.5, GREY_BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, GREY_BORDER),
            ("BACKGROUND", (0, -1), (-1, -1), GREY_HEADER),  # Net Total row
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ])
    )
    
    # Right-align totals
    totals_wrapper = Table([[totals_table]], colWidths=[170 * mm])
    totals_wrapper.setStyle(
        TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ])
    )
    
    story.append(totals_wrapper)
    story.append(Spacer(1, 20))
    
    # === NOTES SECTION ===
    notes = invoice.get("notes", "")
    if notes:
        notes_title = "Notes:" if not is_arabic else reshape_arabic("ملاحظات:")
        notes_data = [
            [Paragraph(f"<b>{notes_title}</b>", bold_style)],
            [Paragraph(maybe_ar(notes), small_style)],
        ]
        notes_table = Table(notes_data, colWidths=[170 * mm])
        notes_table.setStyle(
            TableStyle([
                ("BOX", (0, 0), (-1, -1), 1, GREY_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ])
        )
        story.append(notes_table)
        story.append(Spacer(1, 15))
    
    # === SIGNATURE & STAMP AREA ===
    sig_title = "Authorized Signature & Stamp" if not is_arabic else reshape_arabic("التوقيع والختم")
    
    sig_data = [
        [Paragraph(f"<b>{sig_title}</b>", bold_style)],
        [Spacer(1, 25)],  # Space for signature
        [Paragraph("_" * 40, small_style)],
    ]
    
    sig_table = Table(sig_data, colWidths=[80 * mm], rowHeights=[10 * mm, 25 * mm, 10 * mm])
    sig_table.setStyle(
        TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, GREY_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ])
    )
    
    story.append(sig_table)
    story.append(Spacer(1, 10))
    
    # === FOOTER ===
    footer_text = "Thank you for your business" if not is_arabic else reshape_arabic("شكراً لتعاملكم معنا")
    footer_para = Paragraph(f"<i>{footer_text}</i>", 
                           ParagraphStyle("Footer", parent=styles["Normal"], 
                                        fontName=base_font, fontSize=8, 
                                        alignment=TA_CENTER, textColor=TEXT_GREY))
    story.append(footer_para)
    
    # Build PDF
    doc.build(story)
    
    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
