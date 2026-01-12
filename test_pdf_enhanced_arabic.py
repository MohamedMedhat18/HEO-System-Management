#!/usr/bin/env python3
"""
Test script for enhanced professional PDF generation - ARABIC VERSION
Tests the improved design with Arabic language support
"""

from pathlib import Path
from heo import db, pdf

# Initialize database
db.init_db()

# Create test invoice data - ARABIC VERSION
test_invoice_ar = {
    "invoice_type": "فاتورة التسليم",
    "invoice_number": "INV-2024-001",
    "created_at": "2024-12-22",
    "language": "Arabic",
    "currency": "جنيه مصري",
    "client_name": "شركة ABC للاستشارات",
    "client_phone": "+20 (2) 1234-5678",
    "client_address": "القاهرة، مصر",
    "created_by": 1,
    "created_by_name": "مدير النظام",
    "seller_name": "مكتب الحكمة الهندسي",
    "subtotal": 5000.00,
    "discount": 500.00,
    "tax": 450.00,
    "total": 4950.00,
    "notes": "شكراً لتعاملكم معنا. تم إنشاء هذه الفاتورة من خلال نظام الحكمة الهندسي المتقدم.",
}

test_items_ar = [
    {
        "description": "خدمات الاستشارات المتخصصة",
        "unit": "ساعة",
        "quantity": 40,
        "unit_price": 100.00,
    },
    {
        "description": "الدعم الفني والتنفيذ",
        "unit": "يوم",
        "quantity": 5,
        "unit_price": 200.00,
    },
    {
        "description": "رسوم إدارة المشروع",
        "unit": "مقطوع",
        "quantity": 1,
        "unit_price": 500.00,
    },
]

test_settings_ar = {
    "company_name": "مكتب الحكمة الهندسي",
    "company_address": "القاهرة، مصر",
    "company_phone": "+20 (2) XXXX-XXXX",
    "company_tax_id": "الرقم الضريبي: 123456789",
    "logo_path": "assets/logo.png",
}

# Generate PDF
print("🔧 Generating enhanced professional PDF (Arabic)...")
try:
    pdf_bytes = pdf.build_invoice_pdf(test_invoice_ar, test_items_ar, test_settings_ar)
    
    # Save to file
    output_path = Path("generated_pdfs") / "elegant_ledger_commercial_enhanced_ar.pdf"
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)
    
    print(f"✅ PDF (Arabic) generated successfully: {output_path}")
    print(f"📊 PDF Size: {len(pdf_bytes) / 1024:.2f} KB")
    
except Exception as e:
    print(f"❌ Error generating PDF: {e}")
    import traceback
    traceback.print_exc()
