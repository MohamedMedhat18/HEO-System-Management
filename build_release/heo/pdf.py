"""
Professional PDF Generation Module for HEO System
Optimized design combining stability of original layout with modern visual enhancements
Final Version: Best of both old and new designs merged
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


# Professional Color Scheme - Modern but PDF-safe
HEADER_BG = colors.HexColor("#183475")      # Deep blue for headers
ACCENT_BLUE = colors.HexColor("#3880fa")    # Bright blue for accents
LIGHT_BG = colors.HexColor("#f8f8f8")       # Very light grey for alternating rows
BORDER_GREY = colors.HexColor("#c0c0c0")    # Medium grey for borders
TEXT_BLACK = colors.black                    # Standard black for text
FOOTER_GREY = colors.grey                    # Grey for footer text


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


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    """
    Generate professional PDF invoice - MERGED BEST VERSION
    Combines: Old layout stability + New modern enhancements
    Result: Clean, balanced, professional, PDF-safe design
    """
    buffer = io.BytesIO()

    # Document margins - EXACT from old version for stability
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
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

    # Get ReportLab base styles
    styles = getSampleStyleSheet()
    align = TA_RIGHT if is_arabic else TA_LEFT

    # === OPTIMIZED STYLE DEFINITIONS ===
    
    # Title - balanced between old and new
    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Heading1"],
        fontName=font_bold,
        fontSize=20,  # Old size - more balanced than 22
        alignment=TA_CENTER,
        spaceAfter=10,
        textColor=HEADER_BG,  # New color - professional blue
        leading=24,
    )

    # Normal text - optimized readability
    normal_style = ParagraphStyle(
        "NormalText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10,
        alignment=align,
        leading=14,
        textColor=TEXT_BLACK,  # Standard black for readability
    )

    # Bold labels - modern but subtle
    bold_style = ParagraphStyle(
        "BoldLabel",
        parent=styles["Normal"],
        fontName=font_bold,
        fontSize=10,
        alignment=align,
        leading=14,
        textColor=HEADER_BG,  # Blue for emphasis
    )

    # Footer - clean and simple
    footer_style = ParagraphStyle(
        "FooterText",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        alignment=TA_CENTER,
        textColor=FOOTER_GREY,
        spaceAfter=0,
    )

    # Helper for Arabic text
    def maybe_ar(text: str) -> str:
        return reshape_arabic(str(text)) if is_arabic else str(text)

    # === HEADER SECTION - OLD LAYOUT, MODERN STYLING ===
    logo_path = settings.get("logo_path") or "assets/logo.png"
    company_name = settings.get("company_name", "Company Name")
    company_address = settings.get("company_address", "")
    company_phone = settings.get("company_phone", "")
    company_tax_id = settings.get("company_tax_id", "")

    # Logo
    logo_part = []
    logo_file = Path(logo_path)
    if logo_file.exists():
        try:
            # Old dimensions - proven stable
            img = Image(str(logo_file), width=40 * mm, height=25 * mm)
            logo_part.append(img)
        except Exception:
            pass

    # Company info
    comp_lines = [company_name]
    if company_address:
        comp_lines.append(company_address)
    if company_phone:
        comp_lines.append(f"Phone: {company_phone}")
    if company_tax_id:
        comp_lines.append(f"Tax / CR: {company_tax_id}")

    comp_paras = [Paragraph(maybe_ar(line), normal_style) for line in comp_lines]

    # Header layout - OLD structure
    if is_arabic:
        header_cells = [[comp_paras, logo_part]]
    else:
        header_cells = [[logo_part, comp_paras]]

    # OLD column widths - exact
    header_table = Table(header_cells, colWidths=[90 * mm, 90 * mm])
    
    # Enhanced styling - keeping old structure
    header_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT" if not is_arabic else "LEFT"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                # Modern touch: subtle separator line
                ("LINEBELOW", (0, 0), (-1, -1), 1, BORDER_GREY),
            ]
        )
    )

    story.append(header_table)
    story.append(Spacer(1, 8))  # Old spacing

    # === TITLE - OLD LAYOUT, MODERN COLOR ===
    invoice_type = invoice.get("invoice_type", "Invoice / Quotation")
    title_text = maybe_ar(invoice_type)
    
    story.append(Paragraph(title_text, title_style))
    story.append(Spacer(1, 8))  # Old spacing

    # === META INFO - OLD STRUCTURE ===
    invoice_number = invoice.get("invoice_number", "")
    created_at = invoice.get("created_at", "")
    currency = invoice.get("currency", "USD")

    if is_arabic:
        meta_rows = [
            [Paragraph(reshape_arabic("رقم الفاتورة:"), bold_style), 
             Paragraph(reshape_arabic(invoice_number), normal_style)],
            [Paragraph(reshape_arabic("التاريخ:"), bold_style), 
             Paragraph(reshape_arabic(created_at), normal_style)],
            [Paragraph(reshape_arabic("العملة:"), bold_style), 
             Paragraph(reshape_arabic(currency), normal_style)],
        ]
    else:
        meta_rows = [
            [Paragraph("<b>Invoice No.:</b>", bold_style), 
             Paragraph(invoice_number, normal_style)],
            [Paragraph("<b>Date:</b>", bold_style), 
             Paragraph(created_at, normal_style)],
            [Paragraph("<b>Currency:</b>", bold_style), 
             Paragraph(currency, normal_style)],
        ]

    # OLD column widths
    meta_table = Table(meta_rows, colWidths=[35 * mm, 60 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ]
        )
    )
    
    story.append(meta_table)
    story.append(Spacer(1, 8))  # Old spacing

    # === CLIENT INFO - OLD SIMPLE LAYOUT ===
    client_name = invoice.get("client_name", "")
    client_phone = invoice.get("client_phone", "")
    client_address = invoice.get("client_address", "")

    # Title with modern color
    client_title = "Client" if not is_arabic else reshape_arabic("العميل")
    story.append(Paragraph(client_title, bold_style))
    
    # Client details - old simple format
    client_lines = [client_name]
    if client_phone:
        client_lines.append(client_phone)
    if client_address:
        client_lines.append(client_address)

    for line in client_lines:
        story.append(Paragraph(maybe_ar(line), normal_style))
    
    story.append(Spacer(1, 10))  # Old spacing

    # === ITEMS TABLE - WITH UNIT COLUMN ===
    
    # Headers with Unit column
    if is_arabic:
        item_headers = ["#", "الوصف", "الوحدة", "الكمية", "سعر الوحدة", "الإجمالي"]
        item_headers = [reshape_arabic(h) if h != "#" else h for h in item_headers]
    else:
        item_headers = ["#", "Description", "Unit", "Qty", "Unit Price", "Total"]

    table_data: List[List[Any]] = [item_headers]

    # Item rows with unit column
    for idx, it in enumerate(items, start=1):
        desc = it.get("description", "")
        unit = it.get("unit", "pcs")  # Get unit from item
        qty = it.get("quantity", 0)
        unit_price = it.get("unit_price", 0)
        total_line = qty * unit_price
        desc_text = maybe_ar(desc)
        unit_text = maybe_ar(unit)

        row = [
            str(idx),
            desc_text,
            unit_text,
            f"{qty:.2f}",
            f"{unit_price:.2f}",
            f"{total_line:.2f}",
        ]
        table_data.append(row)

    # Column widths: # | Description | Unit | Qty | Unit Price | Total
    col_widths = [10 * mm, 60 * mm, 15 * mm, 20 * mm, 30 * mm, 35 * mm]

    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    
    # Table styling for 6-column layout
    items_table.setStyle(
        TableStyle(
            [
                # Header row - simple grey background
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), font_bold),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                
                # Grid and borders
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                
                # Body text
                ("FONTNAME", (0, 1), (-1, -1), font_name),
                ("FONTSIZE", (0, 1), (-1, -1), 10),
                
                # Column alignment: # | Description | Unit | Qty | Unit Price | Total
                ("ALIGN", (0, 0), (0, -1), "CENTER"),  # # column
                ("ALIGN", (1, 1), (1, -1), "LEFT"),    # Description column
                ("ALIGN", (2, 1), (2, -1), "CENTER"),  # Unit column
                ("ALIGN", (3, 1), (-1, -1), "RIGHT"),  # Qty, Price, Total - right aligned
                
                # Padding
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(items_table)
    story.append(Spacer(1, 10))  # Old spacing

    # === TOTALS - OLD LAYOUT, MODERN HIGHLIGHT ===
    subtotal = float(invoice.get("subtotal", 0))
    discount = float(invoice.get("discount", 0))
    tax = float(invoice.get("tax", 0))
    total = float(invoice.get("total", 0))

    # Labels
    if is_arabic:
        total_labels = [
            reshape_arabic("الإجمالي قبل الخصم"),
            reshape_arabic("الخصم"),
            reshape_arabic("الضريبة"),
            reshape_arabic("الإجمالي النهائي"),
        ]
    else:
        total_labels = ["Subtotal", "Discount", "Tax", "Grand Total"]

    totals_rows = [
        [Paragraph(total_labels[0], normal_style), f"{subtotal:.2f}"],
        [Paragraph(total_labels[1], normal_style), f"{discount:.2f}"],
        [Paragraph(total_labels[2], normal_style), f"{tax:.2f}"],
        [Paragraph(f"<b>{total_labels[3]}</b>", bold_style), f"<b>{total:.2f}</b>"],
    ]

    # OLD column widths
    totals_table = Table(totals_rows, colWidths=[50 * mm, 30 * mm])
    
    # Enhanced styling - modern Grand Total highlight
    totals_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("FONTNAME", (0, 0), (-1, -2), font_name),
                ("FONTNAME", (0, -1), (-1, -1), font_bold),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                
                # OLD: simple grid for regular rows
                ("GRID", (0, 0), (-1, -2), 0.25, BORDER_GREY),
                
                # NEW: blue highlight for Grand Total
                ("TEXTCOLOR", (0, -1), (-1, -1), colors.white),
                ("BACKGROUND", (0, -1), (-1, -1), ACCENT_BLUE),
                ("BOX", (0, -1), (-1, -1), 0.5, ACCENT_BLUE),
                
                # OLD padding
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )

    # OLD: right-align wrapper
    totals_wrapper = Table([[totals_table]], colWidths=[180 * mm])
    totals_wrapper.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ]
        )
    )

    story.append(totals_wrapper)
    story.append(Spacer(1, 12))  # Old spacing

    # === NOTES - OLD SIMPLE FORMAT ===
    notes = invoice.get("notes", "")
    if notes:
        notes_title = "Notes" if not is_arabic else reshape_arabic("ملاحظات")
        story.append(Paragraph(notes_title, bold_style))
        story.append(Paragraph(maybe_ar(notes), normal_style))
        story.append(Spacer(1, 8))

    # === FOOTER - OLD SIMPLE FORMAT ===
    story.append(Spacer(1, 15))
    
    if is_arabic:
        footer_text = reshape_arabic("شكراً لتعاملكم معنا.")
    else:
        footer_text = "Thank you for your business."
    
    story.append(Paragraph(footer_text, footer_style))

    # Build PDF
    doc.build(story)
    
    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
