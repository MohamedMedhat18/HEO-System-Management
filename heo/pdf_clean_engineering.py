"""Clean Engineering Invoice Template

Matches the structure of generated_pdfs/INV-20251118-0001.pdf with a more
professional, business-like appearance.

Required structure (kept):
1) Header top-left: company name + website
2) Reference area top-right: Client ref + Ref. No (no "test")
3) Title center: "Quotation Request / Tax Invoice"
4) Small table under title right: Date, Ref No, Currency
5) Main table columns: Code, Description, Quantity, Unit Price, To (line subtotal)
6) Totals bottom-right: Sub-Total, Sales, Discount, NET TOTAL (with LE)
7) Signature above footer, footer text: "This is an electronic invoice. Powered by HEO System."

Visual constraints:
- Sans-serif fonts (Helvetica)
- Minimal color (white/black + subtle header shading)
- Clear borders, clean engineering layout
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image


BLACK = colors.black
WHITE = colors.white
GREY_BORDER = colors.HexColor("#B0B0B0")
GREY_HEADER = colors.HexColor("#F2F2F2")
TEXT_GREY = colors.HexColor("#222222")


def _money(amount: float, currency: str = "LE") -> str:
    return f"{amount:,.2f} {currency}".replace(",", ",")


def _sanitize_client_ref(value: Optional[str]) -> str:
    if not value:
        return "................"
    v = str(value).strip()
    if v.lower() == "test":
        return "................"
    return v


def build_invoice_pdf(invoice: Dict[str, Any], items: List[Dict[str, Any]], settings: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=8 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()

    normal = ParagraphStyle(
        "Normal",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=TEXT_GREY,
        alignment=TA_LEFT,
    )
    bold = ParagraphStyle(
        "Bold",
        parent=normal,
        fontName="Helvetica-Bold",
    )
    title = ParagraphStyle(
        "Title",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=18,
        alignment=TA_CENTER,
        textColor=BLACK,
        spaceAfter=6,
    )
    small = ParagraphStyle(
        "Small",
        parent=normal,
        fontSize=8,
        leading=10,
    )

    story: List[Any] = []

    # ---- 1) Header top-left + Logo top-right (match reference header) ----
    company_name = settings.get("company_name", "EL HEKMA ENGINEERING OFFICE Co.")
    website = settings.get("company_website", "www.hekma-eng.com")

    logo_path = settings.get("logo_path") or "assets/logo.png"
    logo_cell: List[Any] = []
    try:
        logo_file = Path(str(logo_path))
        if logo_file.exists():
            # Keep it compact and professional (matches clean engineering style)
            logo_cell.append(Image(str(logo_file), width=26 * mm, height=16 * mm))
    except Exception:
        logo_cell = []

    header_left = [
        Paragraph(company_name, bold),
        Paragraph(f"WEB: {website}", normal),
    ]

    header = Table([[header_left, logo_cell]], colWidths=[120 * mm, 50 * mm])
    header.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREY_HEADER),
                ("LINEBELOW", (0, 0), (-1, -1), 0.8, GREY_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(header)
    story.append(Spacer(1, 10))

    # ---- 4) Title center ----
    story.append(Paragraph("Quotation Request / Tax Invoice", title))

    # ---- 2/5) Reference + Date/Currency area under title (match INV-20251118-0001 ordering) ----
    client_ref = _sanitize_client_ref(
        invoice.get("client_ref") or invoice.get("client_reference") or invoice.get("client_ref_no")
    )
    ref_no = str(invoice.get("invoice_number") or invoice.get("ref_no") or invoice.get("reference") or "")
    created_at = str(invoice.get("created_at") or invoice.get("date") or "")
    currency = str(invoice.get("currency") or "EGP")

    left_ref = Table(
        [
            [Paragraph("Client ref:", normal)],
            [Paragraph(client_ref, normal)],
            [Paragraph("Date:", normal)],
            [Paragraph(created_at, normal)],
        ],
        colWidths=[85 * mm],
    )
    left_ref.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), GREY_HEADER),
                ("BACKGROUND", (0, 2), (0, 2), GREY_HEADER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )

    right_ref = Table(
        [
            [Paragraph("Ref. No.:", normal), Paragraph(ref_no or "................", normal)],
            [Paragraph("Currency:", normal), Paragraph(currency, normal)],
        ],
        colWidths=[22 * mm, 48 * mm],
    )
    right_ref.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.8, GREY_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.3, GREY_BORDER),
                ("BACKGROUND", (0, 0), (0, -1), GREY_HEADER),
                ("BACKGROUND", (1, 0), (1, -1), WHITE),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )

    ref_row = Table([[left_ref, right_ref]], colWidths=[100 * mm, 70 * mm])
    ref_row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(ref_row)
    story.append(Spacer(1, 10))

    # ---- 3) Main table columns original: Code, Description, Quantity, Unit Price, To ----
    headers = ["Code", "Description", "Quantity", "Unit Price", "To"]
    table_data: List[List[Any]] = [headers]

    for it in items:
        code = str(it.get("code") or it.get("item_code") or "")
        desc = str(it.get("description") or "")
        qty = float(it.get("quantity") or it.get("qty") or 0)
        unit_price = float(it.get("unit_price") or 0)
        line_total = float(it.get("total") or it.get("line_total") or (qty * unit_price))
        table_data.append(
            [
                code or "-",
                desc,
                f"{qty:.2f}",
                f"{unit_price:.2f}",
                f"{line_total:.2f}",
            ]
        )

    col_widths = [22 * mm, 78 * mm, 22 * mm, 24 * mm, 24 * mm]

    items_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), GREY_HEADER),
                ("TEXTCOLOR", (0, 0), (-1, 0), BLACK),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                ("BOX", (0, 0), (-1, -1), 0.8, GREY_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.3, GREY_BORDER),
                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 1), (1, -1), "LEFT"),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(items_table)
    story.append(Spacer(1, 12))

    # ---- 6) Totals bottom-right with LE ----
    subtotal = float(invoice.get("subtotal") or 0)
    tax = float(invoice.get("tax") or invoice.get("sales") or 0)
    discount = float(invoice.get("discount") or 0)
    total = float(invoice.get("total") or (subtotal + tax - discount))

    totals_currency = "LE"  # match original footer currency

    totals_rows = [
        [Paragraph("Sub-Total", normal), Paragraph(_money(subtotal, totals_currency), normal)],
        [Paragraph("Sales", normal), Paragraph(_money(tax, totals_currency), normal)],
        [Paragraph("Discount", normal), Paragraph(_money(discount, totals_currency), normal)],
        [Paragraph("NET TOTAL:", bold), Paragraph(_money(total, totals_currency), bold)],
    ]

    totals_table = Table(totals_rows, colWidths=[30 * mm, 32 * mm])
    totals_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.8, GREY_BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.3, GREY_BORDER),
                ("BACKGROUND", (0, -1), (-1, -1), GREY_HEADER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    totals_wrap = Table([["", totals_table]], colWidths=[110 * mm, 60 * mm])
    totals_wrap.setStyle(TableStyle([("ALIGN", (1, 0), (1, 0), "RIGHT")]))
    story.append(totals_wrap)
    story.append(Spacer(1, 14))

    # ---- 7) Signature above footer ----
    seller_title = settings.get("seller_title", "THE SELLER")
    seller_name = settings.get("seller_name", company_name)
    sig_date = created_at.split(" ")[0] if created_at else ""

    sig_left = [
        Paragraph(seller_title, bold),
        Paragraph(seller_name, normal),
    ]

    sig_right = [
        Paragraph("Signature: _______________________", normal),
        Paragraph(f"Date: {sig_date}", normal),
    ]

    sig_row = Table([[sig_left, sig_right]], colWidths=[110 * mm, 60 * mm])
    sig_row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ]
        )
    )
    story.append(sig_row)
    story.append(Spacer(1, 10))

    # Footer line (match wording)
    footer_text = "This is an electronic invoice. Powered by HEO System."
    story.append(Paragraph(footer_text, ParagraphStyle("Footer", parent=small, alignment=TA_LEFT)))

    doc.build(story)

    pdf_value = buffer.getvalue()
    buffer.close()
    return pdf_value
