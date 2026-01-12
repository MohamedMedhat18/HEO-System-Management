"""
نسخة مطابقة 100% للصورة المرجعية
بنفس الألوان والمسافات والتصميم بالظبط
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageTemplate, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import os


# الألوان الدقيقة من الصورة
DARK_BLUE = colors.HexColor('#283e6b')     # هيدر و NET TOTAL
MEDIUM_BLUE = colors.HexColor('#3a5a9a')   # عنوان و header الجدول


class HEOPageTemplate(PageTemplate):
    """صفحة مع علامة HEO المائية"""
    
    def __init__(self, id, frames, pagesize):
        PageTemplate.__init__(self, id, frames, pagesize=pagesize)
    
    def beforeDrawPage(self, canvas, doc):
        """رسم HEO في المنتصف"""
        canvas.saveState()
        canvas.setFont('Helvetica-Bold', 150)
        canvas.setFillColor(colors.HexColor('#eeeeee'))
        canvas.drawCentredString(105*mm, 150*mm, 'HEO')
        canvas.restoreState()


def generate_perfect_invoice(output_file):
    """توليد فاتورة مطابقة 100% للصورة"""
    
    # إعداد المستند
    doc = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        leftMargin=12*mm,
        rightMargin=12*mm,
        topMargin=8*mm,
        bottomMargin=12*mm
    )
    
    # إضافة template مع watermark
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
    template = HEOPageTemplate('heo', [frame], A4)
    doc.addPageTemplates([template])
    
    story = []
    
    # ========== 1. HEADER (Dark Blue) ==========
    header_content = [[
        Paragraph(
            '<font size="15"><b>EL HEKMA ENGINEERING OFFICE Co.</b></font><br/>'
            '<font size="8">WEB: www.hekma-eng.com</font>',
            ParagraphStyle('hdr', textColor=colors.white, alignment=TA_LEFT, leading=17)
        )
    ]]
    
    header_table = Table(header_content, colWidths=[186*mm])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5*mm),
        ('TOPPADDING', (0, 0), (-1, -1), 5*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5*mm),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 3*mm))
    
    # ========== 2. TITLE (Medium Blue) ==========
    title_content = [[
        Paragraph(
            '<font size="12"><b>Quotation Request</b></font>',
            ParagraphStyle('ttl', textColor=colors.white, alignment=TA_CENTER, leading=14)
        )
    ]]
    
    title_table = Table(title_content, colWidths=[186*mm])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), MEDIUM_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6*mm),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 5*mm))
    
    # ========== 3. INFO SECTION ==========
    info_data = [
        [
            Paragraph('<font size="9">Client ref.</font>', ParagraphStyle('lbl', alignment=TA_LEFT)),
            '',
            Paragraph('<font size="9">Date:</font>', ParagraphStyle('lbl', alignment=TA_RIGHT)),
            Paragraph('<font size="9">2025-11-17 17:15:15</font>', ParagraphStyle('val', alignment=TA_LEFT))
        ],
        [
            '',
            '',
            Paragraph('<font size="9">Ref. No.:</font>', ParagraphStyle('lbl', alignment=TA_RIGHT)),
            Paragraph('<font size="9">INV-20251117-0001</font>', ParagraphStyle('val', alignment=TA_LEFT))
        ],
        [
            '',
            '',
            Paragraph('<font size="9">Currency:</font>', ParagraphStyle('lbl', alignment=TA_RIGHT)),
            Paragraph('<font size="9">EGP</font>', ParagraphStyle('val', alignment=TA_LEFT))
        ]
    ]
    
    info_table = Table(info_data, colWidths=[25*mm, 70*mm, 32*mm, 59*mm])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 1*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1*mm),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 5*mm))
    
    # ========== 4. ITEMS TABLE ==========
    items_header = [
        Paragraph('<font size="9"><b>#</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER)),
        Paragraph('<font size="9"><b>Code</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER)),
        Paragraph('<font size="9"><b>Description</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER)),
        Paragraph('<font size="9"><b>Quantity</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER)),
        Paragraph('<font size="9"><b>Unit Price</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER)),
        Paragraph('<font size="9"><b>Total</b></font>', ParagraphStyle('h', textColor=colors.white, alignment=TA_CENTER))
    ]
    
    items_row = [
        Paragraph('<font size="9">1</font>', ParagraphStyle('c', alignment=TA_CENTER)),
        Paragraph('<font size="9">1</font>', ParagraphStyle('c', alignment=TA_CENTER)),
        Paragraph('<font size="9">flowmeter test</font>', ParagraphStyle('c', alignment=TA_CENTER)),
        Paragraph('<font size="9">2.00</font>', ParagraphStyle('c', alignment=TA_CENTER)),
        Paragraph('<font size="9">250.00</font>', ParagraphStyle('c', alignment=TA_CENTER)),
        Paragraph('<font size="9">500.00</font>', ParagraphStyle('c', alignment=TA_CENTER))
    ]
    
    items_data = [items_header, items_row]
    
    items_table = Table(items_data, colWidths=[10*mm, 15*mm, 70*mm, 25*mm, 30*mm, 36*mm])
    items_table.setStyle(TableStyle([
        # Header background
        ('BACKGROUND', (0, 0), (-1, 0), MEDIUM_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        # Padding
        ('TOPPADDING', (0, 0), (-1, -1), 4*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4*mm),
        ('LEFTPADDING', (0, 0), (-1, -1), 2*mm),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2*mm),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 5*mm))
    
    # ========== 5. TOTALS ==========
    totals_data = [
        [
            Paragraph('<font size="10">Sub Total</font>', ParagraphStyle('t', alignment=TA_RIGHT)),
            Paragraph('<font size="10">500.00 LE</font>', ParagraphStyle('t', alignment=TA_RIGHT))
        ],
        [
            Paragraph('<font size="10">Sales (0%)</font>', ParagraphStyle('t', alignment=TA_RIGHT)),
            Paragraph('<font size="10">0.00 LE</font>', ParagraphStyle('t', alignment=TA_RIGHT))
        ],
        [
            Paragraph('<font size="10">Discount (0%)</font>', ParagraphStyle('t', alignment=TA_RIGHT)),
            Paragraph('<font size="10">0.00 LE</font>', ParagraphStyle('t', alignment=TA_RIGHT))
        ]
    ]
    
    totals_table = Table(totals_data, colWidths=[42*mm, 35*mm])
    totals_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2*mm),
    ]))
    
    # محاذاة على اليمين
    totals_wrapper = Table([['', totals_table]], colWidths=[109*mm, 77*mm])
    story.append(totals_wrapper)
    story.append(Spacer(1, 3*mm))
    
    # ========== 6. NET TOTAL (Dark Blue) ==========
    net_data = [[
        Paragraph('<font size="10"><b>NET TOTAL</b></font>', ParagraphStyle('n', textColor=colors.white, alignment=TA_RIGHT)),
        Paragraph('<font size="10"><b>500.00 LE</b></font>', ParagraphStyle('n', textColor=colors.white, alignment=TA_RIGHT))
    ]]
    
    net_table = Table(net_data, colWidths=[42*mm, 35*mm])
    net_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4*mm),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4*mm),
    ]))
    
    net_wrapper = Table([['', net_table]], colWidths=[109*mm, 77*mm])
    story.append(net_wrapper)
    story.append(Spacer(1, 8*mm))
    
    # ========== 7. SIGNATURE ==========
    story.append(Paragraph('<font size="10">THE SELLER</font>', ParagraphStyle('s', alignment=TA_LEFT)))
    story.append(Spacer(1, 1*mm))
    story.append(Paragraph('<font size="10">EL HEKMA ENGINEERING OFFICE Co.</font>', ParagraphStyle('s', alignment=TA_LEFT)))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph('<font size="10">Signature:</font>', ParagraphStyle('s', alignment=TA_LEFT)))
    story.append(Spacer(1, 1*mm))
    story.append(Paragraph('<font size="9">Date: 2025-11-17</font>', ParagraphStyle('s', alignment=TA_LEFT)))
    story.append(Spacer(1, 8*mm))
    
    # ========== 8. FOOTER ==========
    story.append(Paragraph(
        '<font size="7" color="#666666">This is an automatically generated invoice. Powered by HEO System</font>',
        ParagraphStyle('f', alignment=TA_CENTER)
    ))
    
    # بناء PDF
    doc.build(story)
    
    return output_file


if __name__ == "__main__":
    output = r'c:\Users\TW\HEO System Mangement\generated_pdfs\INVOICE_PERFECT_MATCH.pdf'
    os.makedirs(os.path.dirname(output), exist_ok=True)
    
    generate_perfect_invoice(output)
    
    print("DONE! Perfect match created")
    print(f"File: {output}")
    print(f"Size: {os.path.getsize(output):,} bytes")
    
    original = r'c:\Users\TW\HEO System Mangement\generated_pdfs\INV-20251117-0001.pdf'
    if os.path.exists(original):
        print(f"Original: {os.path.getsize(original):,} bytes")
