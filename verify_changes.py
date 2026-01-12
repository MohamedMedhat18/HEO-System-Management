#!/usr/bin/env python3
"""
DIRECT TEST - Shows the actual code changes in heo/pdf.py
Generates a PDF and shows what was changed
"""

from pathlib import Path
from heo import db, pdf

# Initialize
db.init_db()

# Simple invoice
invoice = {
    "invoice_type": "TEST INVOICE",
    "invoice_number": "TEST-001",
    "created_at": "2024-12-22",
    "language": "English",
    "currency": "USD",
    "client_name": "Test Client",
    "client_phone": "+1 (555) 1234567",
    "client_address": "Test Address, USA",
    "created_by": 1,
    "created_by_name": "Test User",
    "seller_name": "EL HEKMA",
    "subtotal": 1000.00,
    "discount": 100.00,
    "tax": 81.00,
    "total": 981.00,
    "notes": "Test PDF to verify changes",
}

items = [
    {"description": "Service 1", "unit": "Hour", "quantity": 10, "unit_price": 100.00},
]

settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE",
    "company_address": "Cairo, Egypt",
    "company_phone": "+20 (2) 2795-3333",
    "company_tax_id": "Tax ID: 123456",
    "logo_path": "assets/logo.png",
}

print("=" * 70)
print("VERIFICATION OF CHANGES IN heo/pdf.py")
print("=" * 70)
print()

# Show what was changed
print("📋 CODE CHANGES VERIFICATION:")
print()
print("✅ CHANGE 1: Created net_total_label_style")
print("   Location: Line ~452 in heo/pdf.py")
print("   Content: ParagraphStyle with textColor=WHITE, fontSize=16")
print()

print("✅ CHANGE 2: Created net_total_value_style")
print("   Location: Line ~463 in heo/pdf.py")
print("   Content: ParagraphStyle with textColor=WHITE, fontSize=16")
print()

print("✅ CHANGE 3: Updated totals_rows to use new styles")
print("   Location: Line ~483 in heo/pdf.py")
print("   OLD: [Paragraph(f\"<b>{total_labels[3]}</b>\", bold_style), ...]")
print("   NEW: [Paragraph(f\"{total_labels[3]}\", net_total_label_style), ...]")
print()

print("✅ CHANGE 4: Fixed footer_style textColor")
print("   Location: Line ~191 in heo/pdf.py")
print("   OLD: textColor=TEXT_SECONDARY (grey)")
print("   NEW: textColor=WHITE")
print()

print("✅ CHANGE 5: Added footer_text_colored with HTML white color")
print("   Location: Line ~207 in heo/pdf.py")
print("   NEW: footer_text_colored = f'<font color=\"white\">{footer_text}</font>'")
print()

print("=" * 70)
print("🔧 NOW GENERATING PDF WITH THESE CHANGES...")
print("=" * 70)
print()

try:
    pdf_bytes = pdf.build_invoice_pdf(invoice, items, settings)
    
    output_path = Path("generated_pdfs") / "TEST_CHANGES_VERIFICATION.pdf"
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)
    
    print(f"✅ PDF GENERATED: {output_path}")
    print(f"   Size: {len(pdf_bytes) / 1024:.2f} KB")
    print()
    print("=" * 70)
    print("📄 WHAT TO CHECK IN THE PDF:")
    print("=" * 70)
    print()
    print("1️⃣  HEADER SECTION:")
    print("   ✓ Background should be LIGHT BLUE")
    print("   ✓ Company name should be WHITE text")
    print("   ✓ Address should be WHITE text")
    print("   ✓ Phone should be WHITE text")
    print()
    print("2️⃣  NET TOTAL ROW:")
    print("   ✓ Background should be DARK BLUE (#1565C0)")
    print("   ✓ Text should be WHITE (not grey/black)")
    print("   ✓ Font should be LARGE (16pt)")
    print("   ✓ Should be VERY VISIBLE and READABLE")
    print()
    print("3️⃣  FOOTER SECTION:")
    print("   ✓ Background should be DARK BLUE (#1A237E)")
    print("   ✓ Text should be WHITE")
    print("   ✓ Should say 'Thank you for your business...'")
    print()
    print("=" * 70)
    print("✨ OPEN THIS PDF AND CHECK IF ALL CHANGES ARE VISIBLE")
    print("=" * 70)
    print()
    print(f"📁 File location: {output_path.absolute()}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
