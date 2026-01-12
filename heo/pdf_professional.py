"""
Professional PDF Generation Module for HEO System
Matches the blue-styled professional template with watermark and modern design
"""

from __future__ import annotations

import io
from typing import Any, Dict, List
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import arabic_reshaper
from bidi.algorithm import get_display


# Enhanced Professional color scheme with Corporate Blue
BLUE_PRIMARY = colors.HexColor("#1A237E")  # Corporate Blue
BLUE_ACCENT = colors.HexColor("#42A5F5")   # Accent Blue
BLUE_LIGHT = colors.HexColor("#E3F2FD")    # Light Blue
BLUE_HEADER_BG = colors.HexColor("#F5F5F5") # Light Grey
GREY_BORDER = colors.HexColor("#BDBDBD")   # Subtle Grey
GREY_LIGHT = colors.HexColor("#FAFAFA")    # Very Light Grey
WATERMARK_COLOR = colors.HexColor("#E8EAF6") # Light Purple-Blue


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


def _draw_watermark_and_border(canvas, doc):
    """Draw HEO watermark and page border"""
    PAGE_WIDTH, PAGE_HEIGHT = A4
    margin = 14
    
    # Draw outer border
    canvas.saveState()
    canvas.setStrokeColor(GREY_BORDER)
    canvas.setLineWidth(2)
    canvas.roundRect(
        margin, margin,
        PAGE_WIDTH - 2*margin, PAGE_HEIGHT - 2*margin,
        15, stroke=1, fill=0
    )
    
    # Draw HEO watermark
    try:
        canvas.setFont("Helvetica-Bold", 92)
        canvas.setFillColor(WATERMARK_COLOR)
        canvas.saveState()
        canvas.translate(PAGE_WIDTH/2, margin + 110)
        canvas.rotate(17)
        canvas.drawCentredString(0, 0, "HEO")
        canvas.restoreState()
    except:
        pass
    
    canvas.restoreState()


def _format_currency(value: float, currency: str = "LE") -> str:
    """Format currency with blue LE symbol"""
    try:
        v = float(value)
    except Exception:
        v = 0.0
    return f"{v:,.2f} <font color='#3880fa'><b>{currency}</b></font>"


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    """
    Generate professional PDF invoice matching the blue template design
    """
    buffer = io.BytesIO()
    
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=14,
        rightMargin=14,
        topMargin=14,
        bottomMargin=14,
    )
    
    story: List[Any] = []
    
    # Determine language (auto)
    language = str(invoice.get("language", ""))
    is_arabic = language.lower().startswith("ar")
    
    # Register fonts
    base_font = "Helvetica"
    bold_font = "Helvetica-Bold"
    arabic_font = _try_register_arabic_font()
    font_name = arabic_font if is_arabic else base_font
    font_bold = arabic_font if is_arabic else bold_font
    
    # Define styles
    h1_style = ParagraphStyle(
        "h1",
        fontName=font_bold,
        fontSize=21,
        textColor=BLUE_PRIMARY,
        alignment=TA_CENTER,
        leading=26
    )
    
    h2_style = ParagraphStyle(
        "h2",
        fontName=font_bold,
        fontSize=14,
        textColor=BLUE_PRIMARY,
        alignment=TA_LEFT
    )
    
    normal_style = ParagraphStyle(
        "normal",
        fontName=font_name,
        fontSize=10,
        alignment=TA_LEFT,
        leading=14
    )
    
    header_info_style = ParagraphStyle(
        "header_info",
        fontName=font_name,
        fontSize=9,
        alignment=TA_LEFT,
        leading=11,
        textColor=colors.HexColor("#222")
    )
    
    # Helper function for text shaping
    def shape_text(text: str) -> str:
        return reshape_arabic(str(text)) if is_arabic else str(text)
    
    # === HEADER SECTION ===
    logo_path = settings.get("logo_path") or "assets/logo.png"
    company_name = settings.get("company_name", "EL HEKMA ENGINEERING OFFICE Co.")
    company_desc = "For Medical Devices & Supplies AND Professional Engineering Solutions"
    company_address = settings.get("company_address", "41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt")
    company_tel = settings.get("company_phone", "+201026531004 / +201147304880")
    company_fax = "+2027932115"
    company_email = "info@heomed.com"
    company_website = "www.heomed.com"
    
    # Logo
    logo_img = None
    logo_file = Path(logo_path)
    if logo_file.exists():
        try:
            logo_img = Image(str(logo_file), width=40, height=40)
        except:
            logo_img = Spacer(1, 40)
    else:
        logo_img = Spacer(1, 40)
    
    # Company header content
    company_content = [
        Paragraph(f"<b>{shape_text(company_name)}</b>", h2_style),
        Paragraph(shape_text(company_desc), normal_style),
        Paragraph(f"<b>ADDRESS:</b> {shape_text(company_address)}", header_info_style),
        Paragraph(f"<b>TEL:</b> {company_tel}  <b>FAX:</b> {company_fax}", header_info_style),
        Paragraph(f"<b>EMAIL:</b> {company_email}  <b>WEB:</b> {company_website}", header_info_style),
    ]
    
    # Header table
    content_width = A4[0] - 28
    header_table = Table(
        [[logo_img, company_content]],
        colWidths=[content_width * 0.13, content_width * 0.87]
    )
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f6f9fc")),
        ('BOX', (0, 0), (-1, -1), 0.9, GREY_BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (1, 0), (1, 0), 16),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 13))
    
    # === TITLE BANNER ===
    invoice_type = invoice.get("invoice_type", "Invoice")
    title_text = shape_text(invoice_type)
    
    title_table = Table(
        [[Paragraph(title_text, h1_style)]],
        colWidths=[content_width]
    )
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), BLUE_LIGHT),
        ('BOX', (0, 0), (0, 0), 1, BLUE_ACCENT),
        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
        ('TOPPADDING', (0, 0), (0, 0), 6),
        ('BOTTOMPADDING', (0, 0), (0, 0), 6),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 6))
    
    # === CLIENT INFO ===
    client_name = invoice.get("client_name", "")
    invoice_date = invoice.get("created_at", "")[:10]  # Date only
    ref_no = invoice.get("invoice_number", "")
    client_phone = invoice.get("client_phone", "")
    client_country = invoice.get("client_country", "Egypt")
    currency = invoice.get("currency", "EGP")
    
    client_info_data = [
        [
            Paragraph(f"<b>Client:</b> {shape_text(client_name)}", normal_style),
            Paragraph(f"<b>Date:</b> {invoice_date}", normal_style),
            Paragraph(f"<b>Ref. No.:</b> {ref_no}", normal_style)
        ],
        [
            Paragraph(f"<b>Tel:</b> {client_phone}", normal_style),
            Paragraph(f"<b>Country:</b> {shape_text(client_country)}", normal_style),
            Paragraph(f"<b>Currency:</b> {currency}", normal_style)
        ]
    ]
    
    client_table = Table(
        client_info_data,
        colWidths=[content_width * 0.34, content_width * 0.33, content_width * 0.33]
    )
    client_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.7, GREY_BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 13),
    ]))
    story.append(client_table)
    story.append(Spacer(1, 13))
    
    # === ITEMS TABLE ===
    table_header_style = ParagraphStyle(
        "table_header",
        fontName=font_bold,
        fontSize=11,
        textColor=colors.white,
        alignment=TA_CENTER
    )
    
    table_cell_style = ParagraphStyle(
        "table_cell",
        fontName=font_name,
        fontSize=10,
        alignment=TA_RIGHT
    )
    
    table_left_style = ParagraphStyle(
        "table_left",
        fontName=font_name,
        fontSize=10,
        alignment=TA_LEFT
    )
    
    # Headers (including Unit column to match legacy layout)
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
    
    # Items rows with robust fallback logic for legacy shapes
    computed_subtotal = 0.0
    for idx, item in enumerate(items or [], 1):
        desc = shape_text(item.get("description", ""))
        code = item.get("code", "")

        # Quantity fallback: quantity or qty or 0
        qty_raw = item.get("quantity") if item.get("quantity") is not None else item.get("qty", 0)
        try:
            qty = float(qty_raw or 0)
        except Exception:
            qty = 0.0

        # Unit text (string)
        unit_text = shape_text(item.get("unit") or item.get("uom") or "")

        # Unit price fallback: unit_price or price or unit (legacy) or 0
        unit_price_raw = (
            item.get("unit_price")
            if item.get("unit_price") is not None
            else (item.get("price") if item.get("price") is not None else item.get("unit", 0))
        )
        try:
            unit_price = float(unit_price_raw or 0)
        except Exception:
            unit_price = 0.0

        # Total fallback: explicit total or qty * unit_price
        total_raw = item.get("total")
        try:
            if total_raw is not None and str(total_raw).strip() != "":
                total_val = float(total_raw)
            else:
                total_val = qty * unit_price
        except Exception:
            total_val = qty * unit_price

        computed_subtotal += float(total_val)

        items_data.append([
            str(idx),
            code,
            Paragraph(desc, table_left_style),
            unit_text,
            f"{qty:.2f}",
            Paragraph(_format_currency(unit_price, currency), table_cell_style),
            Paragraph(_format_currency(total_val, currency), table_cell_style),
        ])
    
    # Adjust column widths to include Unit column
    items_table = Table(
        items_data,
        colWidths=[
            content_width * 0.06,  # #
            content_width * 0.11,  # Code
            content_width * 0.35,  # Description
            content_width * 0.10,  # Unit
            content_width * 0.10,  # Quantity
            content_width * 0.12,  # Unit Price
            content_width * 0.16,  # Total Price
        ]
    )
    
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BLUE_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.2, GREY_BORDER),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BLUE_HEADER_BG]),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ALIGN', (0, 0), (1, -1), 'CENTER'),
        ('ALIGN', (4, 1), (-1, -1), 'RIGHT'),
    ]))
    
    story.append(items_table)
    story.append(Spacer(1, 13))
    
    # === TOTALS ===
    # Compute subtotal with fallbacks: invoice.subtotal or invoice.total or computed from items
    subtotal_raw = invoice.get("subtotal") if invoice.get("subtotal") is not None else invoice.get("total")
    try:
        subtotal = float(subtotal_raw)
    except Exception:
        subtotal = computed_subtotal

    # If still zero / empty, use computed
    if not subtotal:
        subtotal = computed_subtotal

    tax = float(invoice.get("tax") or 0)
    discount = float(invoice.get("discount") or 0)
    net_total = subtotal + tax - discount
    
    totals_data = [
        [Paragraph("Sub-Total:", table_left_style), Paragraph(_format_currency(subtotal, currency), table_cell_style)],
        [Paragraph("Sales:", table_left_style), Paragraph(_format_currency(tax, currency), table_cell_style)],
        [Paragraph("Discount:", table_left_style), Paragraph(_format_currency(discount, currency), table_cell_style)],
    ]
    
    totals_table = Table(totals_data, colWidths=[content_width * 0.55, content_width * 0.45])
    totals_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.8, GREY_BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor("#ecedfa")),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 10))
    
    # NET TOTAL
    net_total_style = ParagraphStyle(
        "net_total",
        fontName=font_bold,
        fontSize=15,
        textColor=BLUE_ACCENT,
        alignment=TA_RIGHT
    )
    
    net_total_table = Table([
        [
            Paragraph("<b>NET TOTAL:</b>", net_total_style),
            Paragraph(f"<b>{_format_currency(net_total, currency)}</b>", net_total_style)
        ]
    ], colWidths=[content_width * 0.55, content_width * 0.45])
    
    net_total_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BLUE_LIGHT),
        ('BOX', (0, 0), (-1, -1), 1, BLUE_ACCENT),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(net_total_table)
    story.append(Spacer(1, 13))
    
    # === SELLER SECTION ===
    seller_label_style = ParagraphStyle(
        "seller_label",
        fontName=font_bold,
        fontSize=10,
        textColor=BLUE_PRIMARY,
        alignment=TA_LEFT
    )
    
    seller_value_style = ParagraphStyle(
        "seller_value",
        fontName=font_name,
        fontSize=10,
        textColor=colors.HexColor("#222"),
        alignment=TA_LEFT
    )
    
    agent_name = invoice.get("agent_name", "")
    
    seller_box = Table([
        [Paragraph("<b>THE SELLER</b>", seller_label_style)],
        [Paragraph(shape_text(company_name), seller_value_style)],
        [Paragraph(f"Signature: <b>{shape_text(agent_name)}</b>", seller_value_style)],
        [Paragraph(f"Date: {invoice_date}", seller_value_style)],
    ], colWidths=[content_width - 40])
    
    seller_box.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, GREY_BORDER),
        ('BACKGROUND', (0, 0), (-1, -1), GREY_LIGHT),
        ('LEFTPADDING', (0, 0), (-1, -1), 14),
        ('RIGHTPADDING', (0, 0), (-1, -1), 14),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(seller_box)
    story.append(Spacer(1, 10))
    
    # === FOOTER ===
    footer_style = ParagraphStyle(
        "footer",
        fontName=font_name,
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#bbb")
    )
    story.append(Paragraph(
        shape_text("This is an electronic invoice. Powered by HEO Systems."),
        footer_style
    ))
    
    # Build PDF
    doc.build(
        story,
        onFirstPage=_draw_watermark_and_border,
        onLaterPages=_draw_watermark_and_border
    )
    
    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
