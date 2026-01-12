"""HEO Quotation PDF Generator

Matches the legacy/reference Quotation Request layout:
- Dark blue header, medium blue title + table header
- Center HEO watermark
- Simple totals with NET TOTAL highlighted

This module provides:
- `build_invoice_pdf(...)` for the Streamlit app (returns PDF bytes)
- `generate_quotation_pdf(...)` for file output (kept for scripts)
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
import io

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageTemplate, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
import os
from datetime import datetime


# Exact colors from reference design
DARK_BLUE = colors.HexColor('#283e6b')
MEDIUM_BLUE = colors.HexColor('#3a5a9a')


class HEOWatermarkTemplate(PageTemplate):
    """Custom page template with HEO watermark in center"""
    
    def __init__(self, id, frames, pagesize):
        PageTemplate.__init__(self, id, frames, pagesize=pagesize)
        self.pagesize = pagesize
    
    def beforeDrawPage(self, canvas, doc):
        """Draw HEO watermark before page content"""
        canvas.saveState()
        # Match reference watermark positioning/size
        canvas.setFont('Helvetica-Bold', 180)
        canvas.setFillColor(colors.HexColor('#f0f0f0'))
        # Center of page (x) and reference y from bottom
        canvas.drawCentredString(A4[0] / 2, 420, 'HEO')
        canvas.restoreState()


def _safe_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _format_dt(value) -> str:
    if isinstance(value, datetime):
        return value.strftime('%Y-%m-%d %H:%M:%S')
    if value is None:
        return ""
    s = str(value)
    # Common app format: "YYYY-MM-DD HH:MM:SS..."
    return s[:19]


def _build_quotation_pdf(doc: SimpleDocTemplate, invoice_data: dict) -> bytes:
    """Build the quotation PDF into `doc` and return the bytes from its underlying buffer."""


def generate_quotation_pdf(output_path, invoice_data):
    """
    Generate quotation PDF matching exact reference design
    
    Args:
        output_path: Path to save the generated PDF
        invoice_data: Dictionary containing:
            - client_name: Client name
            - client_ref: Client reference
            - date: Invoice date (datetime or string)
            - ref_no: Reference number
            - currency: Currency code (e.g., 'EGP')
            - items: List of dicts with keys: code, description, quantity, unit_price, total
            - sub_total: Subtotal amount
            - sales_tax: Sales tax percentage and amount
            - discount: Discount percentage and amount
            - net_total: Final total amount
    """
    
    # Edge-to-edge layout (no outer margins)
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=0,
        rightMargin=0,
        topMargin=0,
        bottomMargin=0,
    )
    
    # Custom page template with HEO watermark
    frame = Frame(0, 0, A4[0], A4[1], id='normal', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    template = HEOWatermarkTemplate('watermark', [frame], A4)
    doc.addPageTemplates([template])
    
    story = []
    
    # ===== HEADER SECTION (Dark Blue) =====
    header_data = [[
        Paragraph(
            '<font size="14"><b>EL HEKMA ENGINEERING OFFICE Co.</b></font><br/>'
            '<font size="8">WEB: www.hekma-eng.com</font>',
            ParagraphStyle('header', textColor=colors.white, alignment=TA_LEFT, leading=18, spaceBefore=0, spaceAfter=0)
        )
    ]]
    
    header_table = Table(header_data, colWidths=[186*mm], rowHeights=[18*mm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 4*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4*mm),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 4*mm))
    
    # ===== TITLE SECTION (Medium Blue) =====
    title_data = [[
        Paragraph('<font size="13"><b>Quotation Request</b></font>', 
                  ParagraphStyle('title', textColor=colors.white, alignment=TA_CENTER, leading=16))
    ]]
    
    title_table = Table(title_data, colWidths=[186*mm], rowHeights=[10*mm])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), MEDIUM_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 6*mm))
    
    # ===== CLIENT INFO SECTION =====
    date_str = _format_dt(invoice_data.get('date'))
    client_ref_val = str(invoice_data.get('client_ref') or '')
    
    # Layout matches the reference PDFs: client ref value appears on the 2nd row.
    info_data = [
        [
            Paragraph('<font size="10">Client ref.</font>', ParagraphStyle('label', alignment=TA_LEFT, leading=14)),
            '',
            Paragraph('<font size="10">Date:</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=14)),
            Paragraph(f'<font size="10">{date_str}</font>', ParagraphStyle('value', alignment=TA_LEFT, leading=14)),
        ],
        [
            '',
            Paragraph(f'<font size="10">{client_ref_val}</font>', ParagraphStyle('value', alignment=TA_LEFT, leading=14)),
            Paragraph('<font size="10">Ref. No.:</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=14)),
            Paragraph(f'<font size="10">{invoice_data.get("ref_no", "")}</font>', ParagraphStyle('value', alignment=TA_LEFT, leading=14)),
        ],
        [
            '',
            '',
            Paragraph('<font size="10">Currency:</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=14)),
            Paragraph(f'<font size="10">{invoice_data.get("currency", "EGP")}</font>', ParagraphStyle('value', alignment=TA_LEFT, leading=14)),
        ],
    ]
    
    info_table = Table(info_data, colWidths=[25*mm, 65*mm, 35*mm, 61*mm])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 1.5*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5*mm),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 6*mm))
    
    # ===== ITEMS TABLE =====
    items_data = [
        [
            Paragraph('<font size="10"><b>#</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12)),
            Paragraph('<font size="10"><b>Code</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12)),
            Paragraph('<font size="10"><b>Description</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12)),
            Paragraph('<font size="10"><b>Quantity</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12)),
            Paragraph('<font size="10"><b>Unit Price</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12)),
            Paragraph('<font size="10"><b>Total Price</b></font>', ParagraphStyle('header', textColor=colors.white, alignment=TA_CENTER, leading=12))
        ]
    ]
    
    # Add items
    for idx, item in enumerate(invoice_data.get('items', []), 1):
        qty = _safe_float(item.get('quantity'))
        unit_price = _safe_float(item.get('unit_price'))
        total_price = item.get('total')
        if total_price is None:
            total_price = qty * unit_price
        total_price = _safe_float(total_price)
        items_data.append([
            Paragraph(f'<font size="10">{idx}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
            Paragraph(f'<font size="10">{item.get("code", "")}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
            Paragraph(f'<font size="10">{item.get("description", "")}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
            Paragraph(f'<font size="10">{qty:.2f}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
            Paragraph(f'<font size="10">{unit_price:.2f}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
            Paragraph(f'<font size="10">{total_price:.2f}</font>', ParagraphStyle('cell', alignment=TA_CENTER, leading=12)),
        ])
    
    items_table = Table(items_data, colWidths=[10*mm, 15*mm, 70*mm, 25*mm, 30*mm, 36*mm])
    items_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), MEDIUM_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.75, colors.HexColor('#cccccc')),
        ('LINEABOVE', (0, 0), (-1, 0), 1, MEDIUM_BLUE),
        ('LINEBELOW', (0, 0), (-1, 0), 1, MEDIUM_BLUE),
        ('LEFTPADDING', (0, 0), (-1, -1), 2*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 3*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3*mm),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 6*mm))
    
    # ===== TOTALS SECTION =====
    amount_suffix = str(invoice_data.get("amount_suffix") or "LE")
    totals_data = [
        [
            Paragraph('<font size="10">Sub-Total</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=13)),
            Paragraph(f'<font size="10">{_safe_float(invoice_data.get("sub_total", 0)):.2f} {amount_suffix}</font>', ParagraphStyle('value', alignment=TA_RIGHT, leading=13))
        ],
        [
            Paragraph(f'<font size="10">Sales ({_safe_float(invoice_data.get("sales_tax_pct", 0)):.1f}%)</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=13)),
            Paragraph(f'<font size="10">{_safe_float(invoice_data.get("sales_tax", 0)):.2f} {amount_suffix}</font>', ParagraphStyle('value', alignment=TA_RIGHT, leading=13))
        ],
        [
            Paragraph(f'<font size="10">Discount ({_safe_float(invoice_data.get("discount_pct", 0)):.1f}%)</font>', ParagraphStyle('label', alignment=TA_RIGHT, leading=13)),
            Paragraph(f'<font size="10">{_safe_float(invoice_data.get("discount", 0)):.2f} {amount_suffix}</font>', ParagraphStyle('value', alignment=TA_RIGHT, leading=13))
        ]
    ]
    
    totals_table = Table(totals_data, colWidths=[45*mm, 35*mm])
    totals_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 2*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2*mm),
    ]))
    
    # Create wrapper table to position on right
    wrapper_data = [['', totals_table]]
    wrapper_table = Table(wrapper_data, colWidths=[106*mm, 80*mm])
    wrapper_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(wrapper_table)
    story.append(Spacer(1, 3*mm))
    
    # ===== NET TOTAL (Dark Blue Box) =====
    net_data = [[
        Paragraph('<font size="11"><b>NET TOTAL:</b></font>', ParagraphStyle('net_label', textColor=colors.white, alignment=TA_RIGHT, leading=13)),
        Paragraph(f'<font size="11"><b>{_safe_float(invoice_data.get("net_total", 0)):.2f} {amount_suffix}</b></font>', ParagraphStyle('net_value', textColor=colors.white, alignment=TA_RIGHT, leading=13)),
    ]]
    
    net_table = Table(net_data, colWidths=[45*mm, 35*mm], rowHeights=[9*mm])
    net_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    # Wrapper for NET TOTAL
    net_wrapper_data = [['', net_table]]
    net_wrapper_table = Table(net_wrapper_data, colWidths=[106*mm, 80*mm])
    net_wrapper_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(net_wrapper_table)
    story.append(Spacer(1, 10*mm))
    
    # ===== SIGNATURE SECTION =====
    story.append(Paragraph('<font size="10"><b>THE SELLER</b></font>', ParagraphStyle('sig', alignment=TA_LEFT, leading=13)))
    story.append(Spacer(1, 1.5*mm))
    story.append(Paragraph('<font size="10">EL HEKMA ENGINEERING OFFICE Co.</font>', ParagraphStyle('sig', alignment=TA_LEFT, leading=13)))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph('<font size="10">Signature: _______________________</font>', ParagraphStyle('sig', alignment=TA_LEFT, leading=13)))
    story.append(Spacer(1, 1.5*mm))
    story.append(Paragraph(f'<font size="9">Date: {datetime.now().strftime("%Y-%m-%d")}</font>', ParagraphStyle('sig', alignment=TA_LEFT, leading=12)))
    story.append(Spacer(1, 10*mm))
    
    # ===== FOOTER =====
    story.append(Paragraph(
        '<font size="7" color="#666666">This is an electronic invoice. Powered by HEO System.</font>',
        ParagraphStyle('footer', alignment=TA_CENTER)
    ))
    
    # Build PDF
    doc.build(story)
    
    return output_path


def build_invoice_pdf(invoice: dict, items: list, settings: dict) -> bytes:
    """App entrypoint: returns PDF bytes for download.

    This is tuned to match the reference layout `INV-20251117-0001.pdf`.
    """

    buffer = io.BytesIO()

    client_ref_val = str(invoice.get("client_ref") or invoice.get("client_name") or "").strip()
    created_at = invoice.get("created_at") or invoice.get("date") or ""
    date_str = _format_dt(created_at)
    date_only = date_str[:10] if date_str else datetime.now().strftime("%Y-%m-%d")
    ref_no = str(invoice.get("invoice_number") or invoice.get("ref_no") or "").strip()
    currency = str(invoice.get("currency") or "EGP").strip()

    subtotal = _safe_float(invoice.get("subtotal", 0))
    sales_tax_pct = _safe_float(invoice.get("tax_percent", invoice.get("tax_rate", 0)))
    sales_tax = _safe_float(invoice.get("tax", 0))
    discount_pct = _safe_float(invoice.get("discount_percent", invoice.get("discount_rate", 0)))
    discount = _safe_float(invoice.get("discount", 0))
    net_total = _safe_float(invoice.get("total", invoice.get("net_total", 0)))

    amount_suffix = "LE"
    if isinstance(settings, dict) and settings.get("amount_suffix"):
        amount_suffix = str(settings.get("amount_suffix"))

    # Edge-to-edge layout (no outer margins)
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=0,
        rightMargin=0,
        topMargin=0,
        bottomMargin=0,
    )

    # Note: ReportLab Frames have a default 6pt padding; set to 0 for true edge-to-edge sections.
    frame = Frame(0, 0, A4[0], A4[1], id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    template = HEOWatermarkTemplate("watermark", [frame], A4)
    doc.addPageTemplates([template])

    story = []
    page_width = A4[0]

    # Internal padding for content blocks (while keeping bars edge-to-edge)
    # Inner content padding while keeping bars edge-to-edge (reference left text starts ~x=54)
    side_pad = 54

    # ==================== HEADER ====================
    header = [[
        Paragraph(
            '<b>EL HEKMA ENGINEERING OFFICE Co.</b><br/>'
            '<font size="8">WEB: www.hekma-eng.com</font>',
            ParagraphStyle("h", textColor=colors.white, fontSize=14, leading=18, leftIndent=side_pad),
        )
    ]]
    header_table = Table(header, colWidths=[page_width])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(header_table)
    # Increase gap to match reference title placement
    story.append(Spacer(1, 36))

    # ==================== TITLE ====================
    title = [[
        Paragraph(
            "<b>Quotation Request</b>",
            ParagraphStyle("t", textColor=colors.white, fontSize=12, alignment=TA_CENTER),
        )
    ]]
    title_table = Table(title, colWidths=[page_width])
    title_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MEDIUM_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(title_table)
    # Match reference spacing between title and info
    story.append(Spacer(1, 32))

    # ==================== INFO ====================
    # Reference shows client ref label on the first line, but the value appears later on its own.
    info = [
        ["Client ref:", "", "Date:", date_str],
        ["", "", "Ref. No.:", ref_no],
        ["", "", "Currency:", currency],
    ]
    info_table = Table(info, colWidths=[60, 160, 60, 175])
    info_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    info_wrap = Table([[info_table]], colWidths=[page_width])
    info_wrap.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), side_pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), side_pad),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(info_wrap)
    # Push down so the client ref value appears as a standalone line like the reference
    story.append(Spacer(1, 19))

    client_ref_par = Paragraph(
        client_ref_val if client_ref_val else " ",
        ParagraphStyle("cr", fontName="Helvetica", fontSize=9, leading=12),
    )
    client_ref_wrap = Table([[client_ref_par]], colWidths=[page_width])
    client_ref_wrap.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), side_pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), side_pad),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(client_ref_wrap)

    # Space before items table header
    story.append(Spacer(1, 34))

    # ==================== ITEMS TABLE ====================
    table_rows = [["#", "Code", "Description", "Quantity", "Unit Price", "Total Price"]]
    for idx, item in enumerate(items or [], 1):
        qty = _safe_float(item.get("qty", item.get("quantity", 0)))
        unit_price = _safe_float(item.get("unit_price", item.get("price", 0)))
        total_price = item.get("total", item.get("line_total"))
        if total_price is None:
            total_price = qty * unit_price
        total_price = _safe_float(total_price)

        table_rows.append([
            str(idx),
            str(item.get("code") or item.get("sku") or ""),
            str(item.get("description") or item.get("product_name") or ""),
            f"{qty:.2f}",
            f"{unit_price:.2f}",
            f"{total_price:.2f}",
        ])

    items_table = Table(table_rows, colWidths=[30, 40, 180, 60, 70, 75])
    items_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), MEDIUM_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    items_wrap = Table([[items_table]], colWidths=[page_width])
    items_wrap.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), side_pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), side_pad),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(items_wrap)

    # Large spacer to match the reference vertical placement (single-page layout)
    story.append(Spacer(1, 280))

    # ==================== TOTALS ====================
    totals = [
        ["Sub-Total", f"{subtotal:.2f} {amount_suffix}"],
        [f"Sales ({sales_tax_pct:.1f}%)", f"{sales_tax:.2f} {amount_suffix}"],
        [f"Discount ({discount_pct:.1f}%)", f"{discount:.2f} {amount_suffix}"],
    ]
    totals_table = Table(totals, colWidths=[100, 80])
    totals_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
    ]))
    totals_wrapper = Table([["", totals_table]], colWidths=[275, 180])
    totals_wrap = Table([[totals_wrapper]], colWidths=[page_width])
    totals_wrap.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), side_pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), side_pad),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(totals_wrap)
    story.append(Spacer(1, 5))

    # ==================== NET TOTAL + SELLER (same row like reference dump) ====================
    net = [["NET TOTAL:", f"{net_total:.2f} {amount_suffix}"]]
    net_table = Table(net, colWidths=[100, 80])
    net_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    seller_lbl = Paragraph("<b>THE SELLER</b>", ParagraphStyle("s", fontSize=9))
    net_and_seller = Table([[seller_lbl, net_table]], colWidths=[275, 180])
    net_and_seller.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    net_wrap = Table([[net_and_seller]], colWidths=[page_width])
    net_wrap.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), side_pad),
        ("RIGHTPADDING", (0, 0), (-1, -1), side_pad),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    story.append(net_wrap)
    story.append(Spacer(1, 8))

    # ==================== SIGNATURE ====================
    story.append(Paragraph("EL HEKMA ENGINEERING OFFICE Co.", ParagraphStyle("s", fontSize=9)))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Signature: _______________________", ParagraphStyle("s", fontSize=9)))
    story.append(Spacer(1, 3))
    story.append(Paragraph(f"Date: {date_only}", ParagraphStyle("s", fontSize=9)))
    story.append(Spacer(1, 20))

    # ==================== FOOTER ====================
    story.append(Paragraph(
        '<font size="7" color="grey">This is an electronic invoice. Powered by HEO System.</font>',
        ParagraphStyle("f", alignment=TA_CENTER),
    ))

    doc.build(story)
    return buffer.getvalue()


# Example usage:
if __name__ == "__main__":
    # Sample data matching the reference design
    sample_data = {
        'client_name': 'test client',
        'client_ref': '',
        'date': datetime(2025, 11, 17, 14, 10, 15),
        'ref_no': 'INV-20251117-0001',
        'currency': 'EGP',
        'items': [
            {
                'code': '1',
                'description': 'flowmeter test',
                'quantity': 2.00,
                'unit_price': 250.00,
                'total': 500.00
            }
        ],
        'sub_total': 500.00,
        'sales_tax_pct': 0,
        'sales_tax': 0.00,
        'discount_pct': 0,
        'discount': 0.00,
        'net_total': 500.00
    }
    
    output = 'generated_pdfs/quotation_copy_paste.pdf'
    os.makedirs('generated_pdfs', exist_ok=True)
    
    generate_quotation_pdf(output, sample_data)
    print(f"✅ PDF generated: {output}")
    print(f"📄 Size: {os.path.getsize(output):,} bytes")
