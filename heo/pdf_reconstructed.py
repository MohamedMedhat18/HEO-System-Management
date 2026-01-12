"""
HEO Invoice PDF Generator - Reconstructed from Reference
Exact layout from original + Modern professional design
"""

from __future__ import annotations
import io
from typing import Any, Dict, List
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, Frame, PageTemplate, BaseDocTemplate
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import arabic_reshaper
from bidi.algorithm import get_display


# Modern Color Palette
COLOR_DEEP_BLUE = colors.HexColor("#183475")
COLOR_BRIGHT_BLUE = colors.HexColor("#3880fa")
COLOR_LIGHT_BLUE = colors.HexColor("#e5eeff")
COLOR_ZEBRA_ROW = colors.HexColor("#f3f7fd")
COLOR_BORDER_GREY = colors.HexColor("#b6c5e3")
COLOR_BLACK = colors.black
COLOR_WHITE = colors.white


def register_arabic_font() -> str:
    """Register Arabic font if available"""
    fonts_dir = Path("assets/fonts")
    candidates = [
        fonts_dir / "Tajawal-Regular.ttf",
        fonts_dir / "Tajawal-Bold.ttf",
        fonts_dir / "Amiri-Regular.ttf",
        fonts_dir / "Arabic-font.ttf",
    ]
    for font_file in candidates:
        if font_file.exists():
            try:
                pdfmetrics.registerFont(TTFont("Arabic", str(font_file)))
                return "Arabic"
            except Exception:
                continue
    return "Helvetica"


def reshape_arabic(text: str) -> str:
    """Reshape Arabic text for proper display"""
    if not text:
        return ""
    try:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    except Exception:
        return text


def format_number(value: float, decimals: int = 2) -> str:
    """Format number with proper decimals"""
    return f"{value:.{decimals}f}"


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    """
    Generate professional PDF invoice with exact reference layout
    OLD structure + NEW modern design
    """
    buffer = io.BytesIO()

    # A4 with exact margins from reference
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    story: List[Any] = []
    
    # Language setup
    language = invoice.get("language", "English")
    is_arabic = language.lower().startswith("arab")
    
    # Font selection
    if is_arabic:
        arabic_font = register_arabic_font()
        font_regular = arabic_font
        font_bold = arabic_font
    else:
        font_regular = "Helvetica"
        font_bold = "Helvetica-Bold"

    # Helper function for Arabic text
    def txt(text: str) -> str:
        return reshape_arabic(text) if is_arabic else text

    # Define styles
    style_title = ParagraphStyle(
        "Title",
        fontName=font_bold,
        fontSize=18,
        alignment=TA_CENTER,
        textColor=COLOR_DEEP_BLUE,
        spaceAfter=6,
        spaceBefore=6,
    )
    
    style_heading = ParagraphStyle(
        "Heading",
        fontName=font_bold,
        fontSize=11,
        textColor=COLOR_DEEP_BLUE,
        spaceAfter=4,
    )
    
    style_normal = ParagraphStyle(
        "Normal",
        fontName=font_regular,
        fontSize=10,
        textColor=COLOR_BLACK,
        alignment=TA_LEFT if not is_arabic else TA_RIGHT,
    )
    
    style_label = ParagraphStyle(
        "Label",
        fontName=font_bold,
        fontSize=9,
        textColor=COLOR_DEEP_BLUE,
    )

    # ==========================================
    # SECTION 1: HEADER (Logo + Company Info)
    # ==========================================
    
    logo_path = settings.get("logo_path", "assets/logo.png")
    company_name = settings.get("company_name", "EL HEKMA ENGINEERING OFFICE Co.")
    company_address = settings.get("company_address", "")
    company_phone = settings.get("company_phone", "")
    company_tax = settings.get("company_tax_id", "")
    
    header_data = []
    logo_cell = []
    
    # Logo
    if Path(logo_path).exists():
        try:
            img = Image(str(logo_path), width=50 * mm, height=30 * mm)
            logo_cell.append(img)
        except Exception:
            logo_cell.append(Paragraph("", style_normal))
    else:
        logo_cell.append(Paragraph("", style_normal))
    
    # Company info
    company_lines = [
        f"<b>{txt(company_name)}</b>",
        txt(company_address) if company_address else "",
        f"TEL: {company_phone}" if company_phone else "",
        f"TAX / CR: {company_tax}" if company_tax else "",
    ]
    company_cell = [Paragraph(line, style_normal) for line in company_lines if line]
    
    header_data = [[logo_cell, company_cell]]
    
    header_table = Table(header_data, colWidths=[55 * mm, 115 * mm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (0, 0), (0, 0), "LEFT"),
        ("ALIGN", (1, 0), (1, 0), "LEFT"),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 10))

    # ==========================================
    # SECTION 2: TITLE
    # ==========================================
    
    invoice_type = invoice.get("invoice_type", "Quotation Request")
    title_text = txt(invoice_type)
    
    # Modern title banner
    title_para = Paragraph(title_text, style_title)
    title_table = Table([[title_para]], colWidths=[170 * mm])
    title_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_LIGHT_BLUE),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("ROUNDEDCORNERS", [8, 8, 8, 8]),
    ]))
    
    story.append(title_table)
    story.append(Spacer(1, 12))

    # ==========================================
    # SECTION 3: CLIENT INFO (3x2 Grid)
    # ==========================================
    
    invoice_number = invoice.get("invoice_number", "")
    invoice_date = invoice.get("created_at", "")
    ref_number = invoice.get("ref_number", "INV-2025-11-18-E3D980")
    client_name = invoice.get("client_name", "")
    client_phone = invoice.get("client_phone", "")
    client_address = invoice.get("client_address", "")
    currency = invoice.get("currency", "EGP")
    
    # Labels
    lbl_client = txt("Client") if not is_arabic else txt("العميل")
    lbl_date = txt("Date") if not is_arabic else txt("التاريخ")
    lbl_ref = txt("Ref. No.") if not is_arabic else txt("الرقم المرجعي")
    lbl_currency = txt("Currency") if not is_arabic else txt("العملة")
    
    client_info_data = [
        [
            Paragraph(f"<b>{lbl_client}:</b> {txt(client_name)}", style_normal),
            Paragraph(f"<b>{lbl_date}:</b> {invoice_date}", style_normal),
            Paragraph(f"<b>{lbl_ref}:</b> {ref_number}", style_normal),
        ],
        [
            Paragraph(f"<b>Tel:</b> {client_phone}", style_normal) if client_phone else Paragraph("", style_normal),
            Paragraph(f"<b>Address:</b> {txt(client_address)}", style_normal) if client_address else Paragraph("", style_normal),
            Paragraph(f"<b>{lbl_currency}:</b> {currency}", style_normal),
        ],
    ]
    
    client_info_table = Table(client_info_data, colWidths=[57 * mm, 57 * mm, 56 * mm])
    client_info_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER_GREY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    
    story.append(client_info_table)
    story.append(Spacer(1, 12))

    # ==========================================
    # SECTION 4: ITEMS TABLE
    # ==========================================
    
    # Headers
    if is_arabic:
        headers = [
            txt("#"),
            txt("الكود"),
            txt("الوصف"),
            txt("الوحدة"),
            txt("الكمية"),
            txt("سعر الوحدة"),
            txt("الإجمالي"),
        ]
    else:
        headers = ["#", "Code", "Description", "Unit", "Quantity", "Unit Price", "Total Price"]
    
    # Build table data
    table_data = [headers]
    
    for idx, item in enumerate(items, start=1):
        code = item.get("code", "")
        desc = txt(item.get("description", ""))
        unit = txt(item.get("unit", "pcs"))
        qty = item.get("quantity", 0)
        unit_price = item.get("unit_price", 0)
        total = qty * unit_price
        
        row = [
            str(idx),
            code,
            desc,
            unit,
            format_number(qty, 2),
            format_number(unit_price, 2),
            format_number(total, 2),
        ]
        table_data.append(row)
    
    # Column widths matching reference PDF
    col_widths = [10 * mm, 20 * mm, 60 * mm, 15 * mm, 20 * mm, 22 * mm, 23 * mm]
    
    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    
    # Modern styling
    style_commands = [
        # Header row - deep blue with white text
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_DEEP_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
        ("FONTNAME", (0, 0), (-1, 0), font_bold),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        
        # Body styling
        ("FONTNAME", (0, 1), (-1, -1), font_regular),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER_GREY),
        
        # Alignment
        ("ALIGN", (0, 1), (0, -1), "CENTER"),  # #
        ("ALIGN", (1, 1), (1, -1), "CENTER"),  # Code
        ("ALIGN", (2, 1), (2, -1), "LEFT"),    # Description
        ("ALIGN", (3, 1), (3, -1), "CENTER"),  # Unit
        ("ALIGN", (4, 1), (-1, -1), "RIGHT"),  # Numbers
        
        # Padding
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]
    
    # Alternating row colors (zebra striping)
    for row_idx in range(1, len(table_data)):
        if row_idx % 2 == 0:
            style_commands.append(
                ("BACKGROUND", (0, row_idx), (-1, row_idx), COLOR_ZEBRA_ROW)
            )
    
    items_table.setStyle(TableStyle(style_commands))
    
    story.append(items_table)
    story.append(Spacer(1, 12))

    # ==========================================
    # SECTION 5: TOTALS (Subtotal / Sales Tax / Discount)
    # ==========================================
    
    subtotal = float(invoice.get("subtotal", 0))
    tax = float(invoice.get("tax", 0))
    discount = float(invoice.get("discount", 0))
    total = float(invoice.get("total", 0))
    
    # Labels
    lbl_subtotal = txt("Sub-Total:") if not is_arabic else txt("المجموع الفرعي:")
    lbl_tax = txt("Sales Tax (5%):") if not is_arabic else txt("ضريبة المبيعات:")
    lbl_discount = txt("Discount (0%):") if not is_arabic else txt("الخصم:")
    
    totals_data = [
        [lbl_subtotal, f"{format_number(subtotal, 2)} {currency}"],
        [lbl_tax, f"{format_number(tax, 2)} {currency}"],
        [lbl_discount, f"{format_number(discount, 2)} {currency}"],
    ]
    
    totals_table = Table(totals_data, colWidths=[120 * mm, 50 * mm])
    totals_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (0, -1), "RIGHT"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, 0), (0, -1), font_bold),
        ("FONTNAME", (1, 0), (1, -1), font_regular),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (-1, -1), COLOR_BLACK),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    
    story.append(totals_table)
    story.append(Spacer(1, 8))

    # ==========================================
    # SECTION 6: NET TOTAL (Highlighted Box)
    # ==========================================
    
    lbl_net_total = txt("NET TOTAL:") if not is_arabic else txt("الإجمالي الصافي:")
    
    net_total_data = [[
        Paragraph(f"<b>{lbl_net_total}</b>", style_heading),
        Paragraph(f"<b>{format_number(total, 2)} {currency}</b>", style_heading)
    ]]
    
    net_total_table = Table(net_total_data, colWidths=[120 * mm, 50 * mm])
    net_total_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BRIGHT_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, -1), COLOR_WHITE),
        ("ALIGN", (0, 0), (0, 0), "RIGHT"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("FONTNAME", (0, 0), (-1, -1), font_bold),
        ("FONTSIZE", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    
    story.append(net_total_table)
    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 7: SELLER SIGNATURE BOX
    # ==========================================
    
    lbl_seller = txt("THE SELLER") if not is_arabic else txt("البائع")
    lbl_signature = txt("Signature:") if not is_arabic else txt("التوقيع:")
    lbl_sig_date = txt("Date:") if not is_arabic else txt("التاريخ:")
    
    seller_data = [
        [Paragraph(f"<b>{lbl_seller}</b>", style_heading)],
        [Paragraph(txt(company_name), style_normal)],
        [Paragraph("", style_normal)],  # Empty space for signature
        [Paragraph(f"{lbl_signature} _________________", style_normal)],
        [Paragraph(f"{lbl_sig_date} {invoice_date}", style_normal)],
    ]
    
    seller_table = Table(seller_data, colWidths=[80 * mm])
    seller_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, COLOR_BORDER_GREY),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    
    story.append(seller_table)
    story.append(Spacer(1, 15))

    # ==========================================
    # SECTION 8: FOOTER
    # ==========================================
    
    footer_style = ParagraphStyle(
        "Footer",
        fontName=font_regular,
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.grey,
    )
    
    footer_text = txt("This is an electronic invoice. Powered by HEO Systems.")
    story.append(Paragraph(footer_text, footer_style))

    # ==========================================
    # BUILD PDF
    # ==========================================
    
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes
