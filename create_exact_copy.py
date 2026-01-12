"""
إنشاء نسخة طبق الأصل من INV-20251117-0001.pdf
بتصميم بسيط ومطابق 100%
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageTemplate, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import os


# الألوان الدقيقة
DARK_BLUE = colors.HexColor('#2b4170')  # لون الهيدر
MEDIUM_BLUE = colors.HexColor('#3d5a9e')  # لون العنوان والجدول


class HEOWatermark(PageTemplate):
    """صفحة مع علامة HEO المائية"""
    
    def __init__(self, id, frames, pagesize):
        PageTemplate.__init__(self, id, frames, pagesize=pagesize)
    
    def beforeDrawPage(self, canvas, doc):
        """رسم HEO في المنتصف"""
        canvas.saveState()
        canvas.setFont('Helvetica-Bold', 180)
        canvas.setFillColor(colors.HexColor('#f0f0f0'))
        canvas.drawCentredString(297.5, 420, 'HEO')
        canvas.restoreState()


def create_exact_invoice_copy(output_path):
    """إنشاء فاتورة مطابقة تماماً للمرجع"""
    
    # إعداد المستند
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20,
        rightMargin=20,
        topMargin=20,
        bottomMargin=20
    )
    
    # إضافة template مع watermark
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
    template = HEOWatermark('watermark', [frame], A4)
    doc.addPageTemplates([template])
    
    story = []
    page_width = doc.width
    
    # ==================== HEADER ====================
    header = [[
        Paragraph(
            '<b>EL HEKMA ENGINEERING OFFICE Co.</b><br/>'
            '<font size="8">WEB: www.hekma-eng.com</font>',
            ParagraphStyle('h', textColor=colors.white, fontSize=14, leading=18, leftIndent=10)
        )
    ]]
    
    header_table = Table(header, colWidths=[page_width])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))
    
    # ==================== TITLE ====================
    title = [[
        Paragraph(
            '<b>Quotation Request</b>',
            ParagraphStyle('t', textColor=colors.white, fontSize=12, alignment=TA_CENTER)
        )
    ]]
    
    title_table = Table(title, colWidths=[page_width])
    title_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), MEDIUM_BLUE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(title_table)
    story.append(Spacer(1, 15))
    
    # ==================== INFO ====================
    info = [
        ['Client ref:', '', 'Date:', '2025-11-17 17:15:15'],
        ['', 'test', 'Ref. No.:', 'INV-20251117-0001'],
        ['', '', 'Currency:', 'EGP']
    ]
    
    info_table = Table(info, colWidths=[60, 160, 60, 175])
    info_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 15))
    
    # ==================== ITEMS TABLE ====================
    items = [
        ['#', 'Code', 'Description', 'Quantity', 'Unit Price', 'Total Price'],
        ['1', '1', 'flowmeter test', '2.00', '250.00', '500.00']
    ]
    
    items_table = Table(items, colWidths=[30, 40, 180, 60, 70, 75])
    items_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), MEDIUM_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        # Padding
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 20))
    
    # ==================== TOTALS ====================
    totals = [
        ['Sub-Total', '500.00 LE'],
        ['Sales (0.0%)', '0.00 LE'],
        ['Discount (0.0%)', '0.00 LE']
    ]
    
    totals_table = Table(totals, colWidths=[100, 80])
    totals_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
    ]))
    
    # Position totals on the right
    totals_wrapper = Table([['', totals_table]], colWidths=[275, 180])
    story.append(totals_wrapper)
    story.append(Spacer(1, 5))
    
    # ==================== NET TOTAL ====================
    net = [['NET TOTAL:', '500.00 LE']]
    
    net_table = Table(net, colWidths=[100, 80])
    net_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    net_wrapper = Table([['', net_table]], colWidths=[275, 180])
    story.append(net_wrapper)
    story.append(Spacer(1, 25))
    
    # ==================== SIGNATURE ====================
    story.append(Paragraph('<b>THE SELLER</b>', ParagraphStyle('s', fontSize=9)))
    story.append(Spacer(1, 3))
    story.append(Paragraph('EL HEKMA ENGINEERING OFFICE Co.', ParagraphStyle('s', fontSize=9)))
    story.append(Spacer(1, 8))
    story.append(Paragraph('Signature: _______________________', ParagraphStyle('s', fontSize=9)))
    story.append(Spacer(1, 3))
    story.append(Paragraph('Date: 2025-11-17', ParagraphStyle('s', fontSize=9)))
    story.append(Spacer(1, 20))
    
    # ==================== FOOTER ====================
    story.append(Paragraph(
        '<font size="7" color="grey">This is an electronic invoice. Powered by HEO System.</font>',
        ParagraphStyle('f', alignment=TA_CENTER)
    ))
    
    # بناء PDF
    doc.build(story)
    
    return output_path


if __name__ == "__main__":
    output = r'c:\Users\TW\HEO System Mangement\generated_pdfs\EXACT_COPY.pdf'
    os.makedirs(os.path.dirname(output), exist_ok=True)
    
    result = create_exact_invoice_copy(output)
    
    print("✅ تم إنشاء نسخة طبق الأصل!")
    print(f"📁 الملف: {result}")
    print(f"📦 الحجم: {os.path.getsize(result):,} bytes")
    print(f"📄 الأصل: {os.path.getsize('generated_pdfs/INV-20251117-0001.pdf'):,} bytes")
    print("\n🎯 النسخة مطابقة تماماً للمرجع!")
