
from __future__ import annotations

import io
from typing import Any, Dict, List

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
from pathlib import Path


def _try_register_arabic_font() -> str:
    # Try to register an Arabic-capable font from assets/fonts. Returns the font name.
    fonts_dir = Path("assets/fonts")
    candidates = [
        fonts_dir / "Tajawal-Regular.ttf",
        fonts_dir / "Amiri-Regular.ttf",
        fonts_dir / "Arabic-font.ttf",
    ]
    for f in candidates:
        if f.exists():
            pdfmetrics.registerFont(TTFont("HEO_ARABIC", str(f)))
            return "HEO_ARABIC"
    # fallback
    return "Helvetica"


def reshape_arabic(text: str) -> str:
    if not text:
        return ""
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def build_invoice_pdf(
    invoice: Dict[str, Any],
    items: List[Dict[str, Any]],
    settings: Dict[str, Any],
) -> bytes:
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    story: List[Any] = []

    language = invoice.get("language", "English")
    is_arabic = language.lower().startswith("arab")

    # Fonts & styles
    base_font = "Helvetica"
    arabic_font = _try_register_arabic_font()
    font_name = arabic_font if is_arabic else base_font

    styles = getSampleStyleSheet()

    align = TA_RIGHT if is_arabic else TA_LEFT

    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontName=font_name,
        fontSize=20,
        alignment=TA_CENTER,
        spaceAfter=10,
    )

    normal_style = ParagraphStyle(
        "Normal",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10,
        alignment=align,
    )

    bold_style = ParagraphStyle(
        "Bold",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10,
        alignment=align,
        leading=14,
    )

    # Header: Logo + Company Info
    logo_path = settings.get("logo_path") or "assets/logo.png"
    company_name = settings.get("company_name", "Company Name")
    company_address = settings.get("company_address", "")
    company_phone = settings.get("company_phone", "")
    company_tax_id = settings.get("company_tax_id", "")

    header_cells = []

    # Left: Logo
    logo_part = []
    logo_file = Path(logo_path)
    if logo_file.exists():
        img = Image(str(logo_file), width=40 * mm, height=25 * mm)
        logo_part.append(img)

    # Right: Company info (or left if Arabic, visually they swap)
    comp_lines = [company_name]
    if company_address:
        comp_lines.append(company_address)
    if company_phone:
        comp_lines.append(company_phone)
    if company_tax_id:
        comp_lines.append(f"Tax / CR: {company_tax_id}")

    def maybe_ar(text: str) -> str:
        return reshape_arabic(text) if is_arabic else text

    comp_paras = [Paragraph(maybe_ar(line), normal_style) for line in comp_lines]

    if is_arabic:
        # info on the left, logo on the right visually
        header_cells = [[comp_paras, logo_part]]
    else:
        header_cells = [[logo_part, comp_paras]]

    header_table = Table(header_cells, colWidths=[90 * mm, 90 * mm])
    header_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(header_table)
    story.append(Spacer(1, 8))

    # Title
    title_text = "Invoice / Quotation" if not is_arabic else reshape_arabic("فاتورة / عرض سعر")
    story.append(Paragraph(title_text, title_style))
    story.append(Spacer(1, 8))

    # Invoice meta
    invoice_number = invoice.get("invoice_number", "")
    created_at = invoice.get("created_at", "")
    currency = invoice.get("currency", "USD")

    if is_arabic:
        meta_rows = [
            [Paragraph(reshape_arabic("رقم الفاتورة:"), bold_style), Paragraph(reshape_arabic(invoice_number), normal_style)],
            [Paragraph(reshape_arabic("التاريخ:"), bold_style), Paragraph(reshape_arabic(created_at), normal_style)],
            [Paragraph(reshape_arabic("العملة:"), bold_style), Paragraph(reshape_arabic(currency), normal_style)],
        ]
    else:
        meta_rows = [
            [Paragraph("Invoice No.:", bold_style), Paragraph(invoice_number, normal_style)],
            [Paragraph("Date:", bold_style), Paragraph(created_at, normal_style)],
            [Paragraph("Currency:", bold_style), Paragraph(currency, normal_style)],
        ]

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
    story.append(Spacer(1, 8))

    # Client block
    client_name = invoice.get("client_name", "")
    client_phone = invoice.get("client_phone", "")
    client_address = invoice.get("client_address", "")

    client_title = "Client" if not is_arabic else reshape_arabic("العميل")
    client_lines = [client_name]
    if client_phone:
        client_lines.append(client_phone)
    if client_address:
        client_lines.append(client_address)

    story.append(Paragraph(client_title, bold_style))
    for line in client_lines:
        story.append(Paragraph(maybe_ar(line), normal_style))
    story.append(Spacer(1, 10))

    # Items table
    item_header_en = ["#", "Description", "Qty", "Unit Price", "Total"]
    item_header_ar = ["#", "الوصف", "الكمية", "سعر الوحدة", "الإجمالي"]
    headers = item_header_ar if is_arabic else item_header_en

    table_data: List[List[Any]] = [headers]

    for idx, it in enumerate(items, start=1):
        desc = it.get("description", "")
        qty = it.get("quantity", 0)
        unit_price = it.get("unit_price", 0)
        total_line = qty * unit_price
        desc_text = maybe_ar(desc)

        row = [idx, desc_text, qty, f"{unit_price:.2f}", f"{total_line:.2f}"]
        table_data.append(row)

    col_widths = [10 * mm, 80 * mm, 20 * mm, 30 * mm, 30 * mm]

    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
            ]
        )
    )

    story.append(items_table)
    story.append(Spacer(1, 10))

    # Totals
    subtotal = float(invoice.get("subtotal", 0))
    discount = float(invoice.get("discount", 0))
    tax = float(invoice.get("tax", 0))
    total = float(invoice.get("total", 0))

    if is_arabic:
        labels = [
            reshape_arabic("الإجمالي قبل الخصم"),
            reshape_arabic("الخصم"),
            reshape_arabic("الضريبة"),
            reshape_arabic("الإجمالي النهائي"),
        ]
    else:
        labels = ["Subtotal", "Discount", "Tax", "Grand Total"]

    totals_rows = [
        [labels[0], f"{subtotal:.2f}"],
        [labels[1], f"{discount:.2f}"],
        [labels[2], f"{tax:.2f}"],
        [labels[3], f"{total:.2f}"],
    ]

    totals_table = Table(totals_rows, colWidths=[50 * mm, 30 * mm])
    totals_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
                ("FONTNAME", (0, 0), (-1, -2), font_name),
                ("FONTNAME", (0, -1), (-1, -1), font_name),
                ("TEXTCOLOR", (0, -1), (-1, -1), colors.black),
                ("BACKGROUND", (0, -1), (-1, -1), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ]
        )
    )

    totals_wrapper = Table([[totals_table]], colWidths=[180 * mm])
    totals_wrapper.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "RIGHT"),
            ]
        )
    )

    story.append(totals_wrapper)
    story.append(Spacer(1, 12))

    # Notes
    notes = invoice.get("notes", "")
    if notes:
        notes_title = "Notes" if not is_arabic else reshape_arabic("ملاحظات")
        story.append(Paragraph(notes_title, bold_style))
        story.append(Paragraph(maybe_ar(notes), normal_style))
        story.append(Spacer(1, 8))

    # Footer
    footer_text_en = "Thank you for your business."
    footer_text_ar = reshape_arabic("شكراً لتعاملكم معنا.")
    footer_text = footer_text_ar if is_arabic else footer_text_en

    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
    )
    story.append(Spacer(1, 15))
    story.append(Paragraph(footer_text, footer_style))

    doc.build(story)
    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
