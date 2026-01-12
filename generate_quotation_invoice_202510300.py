"""Quotation Invoice PDF Generator for EL HEKMA ENGINEERING OFFICE

Generates a formal "QUOTATION INVOICE" PDF with the following layout:
- Top centered header with company name and tagline
- Centered contact banner
- Centered document title "QUOTATION INVOICE"
- Two-column info section (left: CLIENT INFORMATION box, right: invoice info)
- Main items table with specific column width ratios
- Totals summary box aligned to the right
- Signature block at bottom right
- Centered footer with thank you message, website, and copyright

This script uses ReportLab and is designed to be consistent with the
rest of the HEO PDF utilities.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
)
from pathlib import Path
from typing import List, Dict, Any


# ---------------------------------------------------------------------------
# BASIC COLOR PALETTE (aligned with other invoices)
# ---------------------------------------------------------------------------
CORPORATE_BLUE = colors.HexColor("#1E40AF")    # Deep Blue
ACCENT_BLUE = colors.HexColor("#0EA5E9")       # Accent Blue
TEXT_PRIMARY = colors.HexColor("#0F172A")      # Dark text
TEXT_SECONDARY = colors.HexColor("#64748B")    # Grey text
BORDER_COLOR = colors.HexColor("#CBD5E1")      # Soft border
LIGHT_BG = colors.HexColor("#F8FAFC")          # Light background


def create_styles() -> dict:
    """Create paragraph styles for the quotation invoice."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        'HeaderCompany',
        fontName='Helvetica-Bold',
        fontSize=18,
        textColor=TEXT_PRIMARY,
        alignment=TA_CENTER,
        spaceAfter=2,
    ))

    styles.add(ParagraphStyle(
        'HeaderTagline',
        fontName='Helvetica',
        fontSize=11,
        textColor=TEXT_SECONDARY,
        alignment=TA_CENTER,
        spaceAfter=6,
    ))

    styles.add(ParagraphStyle(
        'ContactBanner',
        fontName='Helvetica',
        fontSize=8.5,
        textColor=TEXT_SECONDARY,
        alignment=TA_CENTER,
        spaceAfter=10,
    ))

    styles.add(ParagraphStyle(
        'DocTitle',
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=TEXT_PRIMARY,
        alignment=TA_CENTER,
        spaceAfter=12,
    ))

    styles.add(ParagraphStyle(
        'BoxTitle',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=CORPORATE_BLUE,
        alignment=TA_LEFT,
        spaceAfter=4,
    ))

    styles.add(ParagraphStyle(
        'NormalText',
        fontName='Helvetica',
        fontSize=9,
        textColor=TEXT_PRIMARY,
        alignment=TA_LEFT,
        leading=11,
        spaceAfter=2,
    ))

    styles.add(ParagraphStyle(
        'RightText',
        fontName='Helvetica',
        fontSize=9,
        textColor=TEXT_PRIMARY,
        alignment=TA_RIGHT,
        leading=11,
        spaceAfter=2,
    ))

    styles.add(ParagraphStyle(
        'TableHeader',
        fontName='Helvetica-Bold',
        fontSize=8,
        textColor=colors.white,
        alignment=TA_CENTER,
    ))

    styles.add(ParagraphStyle(
        'TableCell',
        fontName='Helvetica',
        fontSize=8,
        textColor=TEXT_PRIMARY,
        alignment=TA_LEFT,
    ))

    styles.add(ParagraphStyle(
        'Footer',
        fontName='Helvetica',
        fontSize=8,
        textColor=TEXT_SECONDARY,
        alignment=TA_CENTER,
        spaceBefore=14,
    ))

    styles.add(ParagraphStyle(
        'BoldLabel',
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=TEXT_PRIMARY,
        alignment=TA_LEFT,
    ))

    return styles


def build_quotation_invoice(
    output_filename: str,
    items: List[Dict[str, Any]],
    subtotal: float,
    tax: float,
    discount: float,
) -> str:
    """Generate the QUOTATION INVOICE PDF with the requested layout.

    Parameters
    ----------
    output_filename : str
        Path where the PDF will be written.
    items : list of dict
        Each dict must contain: code, description, qty, unit_price.
    subtotal : float
        Subtotal amount for all items.
    tax : float
        Tax amount.
    discount : float
        Discount amount.
    """

    styles = create_styles()

    # 1 inch margins on all sides
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=A4,
        leftMargin=inch,
        rightMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
        title="Quotation Invoice",
    )

    story = []

    # Content width for tables
    page_width, _ = A4
    content_width = page_width - 2 * inch

    # -----------------------------------------------------------------------
    # 1. PAGE LAYOUT & BRANDING
    # -----------------------------------------------------------------------
    # Optional logo at top-right if available
    logo_path = Path("assets/logo.png")
    if logo_path.exists():
        try:
            logo_img = Image(str(logo_path), width=80, height=40)
            logo_table = Table([[logo_img]], colWidths=[content_width])
            logo_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ('TOPPADDING', (0, 0), (-1, -1), 0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(logo_table)
        except Exception:
            # If logo loading fails, continue without breaking PDF generation
            pass

    story.append(Paragraph("EL HEKMA ENGINEERING OFFICE", styles['HeaderCompany']))
    story.append(Paragraph("Professional Engineering Solutions", styles['HeaderTagline']))

    contact_text = (
        "41 Al-Mawardi Street, Al-Qasr Al-Aini, Cairo, Egypt" "<br/>"
        "Tel: +201026531004 / +201147304880 | Fax: +2027932115" "<br/>"
        "Email: info@heomed.com | Website: https://heomed.com/"
    )
    story.append(Paragraph(contact_text, styles['ContactBanner']))

    story.append(Paragraph("QUOTATION INVOICE", styles['DocTitle']))

    # -----------------------------------------------------------------------
    # 2. TWO-COLUMN INFORMATION SECTION
    # -----------------------------------------------------------------------
    # Left: CLIENT INFORMATION box
    client_box_data = [
        [Paragraph("CLIENT INFORMATION", styles['BoxTitle'])],
        [Paragraph("Client: El Fagr For Medical Devices", styles['NormalText'])],
        [Paragraph("Tel: 01116116090", styles['NormalText'])],
        [Paragraph("Address: Cairo, Egypt", styles['NormalText'])],
    ]

    client_box = Table(client_box_data, colWidths=[content_width * 0.5])
    client_box.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.8, BORDER_COLOR),
        ('BACKGROUND', (0, 0), (-1, 0), LIGHT_BG),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

    # Right: Invoice info aligned to right margin
    invoice_info_data = [
        [Paragraph("Date: 2025-10-25", styles['RightText'])],
        [Paragraph("Invoice No.: 202510300", styles['RightText'])],
        [Paragraph("Currency: EGP", styles['RightText'])],
    ]
    invoice_info = Table(invoice_info_data, colWidths=[content_width * 0.5])
    invoice_info.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))

    info_table = Table(
        [[client_box, invoice_info]],
        colWidths=[content_width * 0.5, content_width * 0.5],
    )
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
    ]))

    story.append(info_table)
    story.append(Spacer(1, 14))

    # -----------------------------------------------------------------------
    # 3. MAIN ITEMS TABLE (FULL WIDTH)
    # -----------------------------------------------------------------------
    table_data: List[List[Any]] = []

    # Header row
    table_data.append([
        Paragraph("#", styles['TableHeader']),
        Paragraph("Item Code", styles['TableHeader']),
        Paragraph("Description", styles['TableHeader']),
        Paragraph("Quantity", styles['TableHeader']),
        Paragraph("Unit Price", styles['TableHeader']),
        Paragraph("Total", styles['TableHeader']),
    ])

    # Data rows
    running_index = 1
    for item in items:
        code = str(item.get('code', ''))
        desc = str(item.get('description', ''))
        qty = float(item.get('qty', 0))
        unit_price = float(item.get('unit_price', 0))
        line_total = qty * unit_price

        table_data.append([
            Paragraph(str(running_index), styles['TableCell']),
            Paragraph(code, styles['TableCell']),
            Paragraph(desc, styles['TableCell']),
            Paragraph(f"{qty:.2f}", styles['TableCell']),
            Paragraph(f"{unit_price:,.2f}", styles['TableCell']),
            Paragraph(f"{line_total:,.2f}", styles['TableCell']),
        ])
        running_index += 1

    # Column widths based on required percentages
    col_widths = [
        content_width * 0.05,  # #
        content_width * 0.15,  # Item Code
        content_width * 0.45,  # Description
        content_width * 0.10,  # Quantity
        content_width * 0.10,  # Unit Price
        content_width * 0.15,  # Total
    ]

    items_table = Table(table_data, colWidths=col_widths, hAlign='LEFT')
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), CORPORATE_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8.5),
        ('GRID', (0, 0), (-1, -1), 0.4, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ('ALIGN', (0, 1), (0, -1), 'CENTER'),
        ('ALIGN', (1, 1), (1, -1), 'CENTER'),
        ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

    story.append(items_table)
    story.append(Spacer(1, 14))

    # -----------------------------------------------------------------------
    # 4. TOTALS SUMMARY & SIGNATURE (BOTTOM RIGHT)
    # -----------------------------------------------------------------------
    net_total = subtotal + tax - discount

    totals_rows = [
        [Paragraph("TOTALS SUMMARY", styles['BoldLabel']), ""],
        [Paragraph("Subtotal", styles['NormalText']), Paragraph(f"{subtotal:,.2f}", styles['RightText'])],
        [Paragraph("Tax", styles['NormalText']), Paragraph(f"{tax:,.2f}", styles['RightText'])],
        [Paragraph("Discount", styles['NormalText']), Paragraph(f"{discount:,.2f}", styles['RightText'])],
        [Paragraph("NET TOTAL", styles['BoldLabel']), Paragraph(f"{net_total:,.2f}", styles['RightText'])],
    ]

    totals_table = Table(totals_rows, colWidths=[content_width * 0.45, content_width * 0.25])
    totals_table.setStyle(TableStyle([
        ('SPAN', (0, 0), (-1, 0)),
        ('BACKGROUND', (0, 0), (-1, 0), ACCENT_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOX', (0, 0), (-1, -1), 0.8, CORPORATE_BLUE),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
    ]))

    # Wrap totals to right side
    totals_wrapper = Table(
        [["", totals_table]],
        colWidths=[content_width - (content_width * 0.70), content_width * 0.70],
    )
    totals_wrapper.setStyle(TableStyle([
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))

    story.append(totals_wrapper)
    story.append(Spacer(1, 24))

    # Signature line at bottom right
    signature_data = [
        ["", Paragraph("THE SELLER", styles['BoldLabel'])],
        ["", Paragraph("______________________________", styles['NormalText'])],
        ["", Paragraph("Dr. Baher Nabil", styles['NormalText'])],
    ]

    signature_table = Table(signature_data, colWidths=[content_width * 0.60, content_width * 0.40])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))

    story.append(signature_table)

    # -----------------------------------------------------------------------
    # 5. FOOTER
    # -----------------------------------------------------------------------
    footer_text = (
        "Thank you for your business!  |  "
        "https://heomed.com/  |  "
        "(c) 2024 EL HEKMA Engineering Office"
    )
    story.append(Spacer(1, 18))
    story.append(Paragraph(footer_text, styles['Footer']))

    # Build PDF
    doc.build(story)

    print(f"PDF generated successfully: {output_filename}")
    return output_filename


if __name__ == "__main__":
    # Example usage with placeholder numeric values.
    # Replace qty/unit_price/subtotal/tax/discount with
    # the exact values from items FOF_02 .. FVR_05.
    sample_items = [
        {"code": "FOF_02", "description": "Item FOF_02", "qty": 1, "unit_price": 0.0},
        {"code": "FST_01", "description": "Item FST_01", "qty": 1, "unit_price": 0.0},
        {"code": "FVR_05", "description": "Item FVR_05", "qty": 1, "unit_price": 0.0},
    ]

    # These are placeholders; adjust them to match the true invoice.
    placeholder_subtotal = 0.0
    placeholder_tax = 0.0
    placeholder_discount = 0.0

    output = build_quotation_invoice(
        output_filename="Quotation_Invoice_202510300.pdf",
        items=sample_items,
        subtotal=placeholder_subtotal,
        tax=placeholder_tax,
        discount=placeholder_discount,
    )

    print(f"Generated: {Path(output).resolve()}")
