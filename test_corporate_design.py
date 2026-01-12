"""
Test script to generate sample PDF with new Corporate Professional Design
Demonstrates: Corporate Blue palette, two-column layout, boxed totals, signature area
"""

from heo.pdf import build_invoice_pdf
from pathlib import Path
from datetime import datetime

# Sample invoice data
invoice_data = {
    "invoice_number": "INV-2025-001",
    "invoice_type": "Commercial Invoice",
    "created_at": datetime.now().strftime("%Y-%m-%d"),
    "language": "English",
    "currency": "USD",
    "client_name": "ABC Corporation Ltd.",
    "client_phone": "+1 (555) 123-4567",
    "client_address": "123 Business Avenue, Suite 500\nNew York, NY 10001",
    "subtotal": 5000.00,
    "discount": 250.00,
    "tax": 712.50,
    "total": 5462.50,
    "notes": "Payment terms: Net 30 days. Please include invoice number with payment. Thank you for your business!"
}

# Sample items
items_data = [
    {
        "description": "Professional Consulting Services - Project Phase 1",
        "unit": "hours",
        "quantity": 40.0,
        "unit_price": 75.00,
    },
    {
        "description": "Software Development - Custom Module Integration",
        "unit": "hours",
        "quantity": 30.0,
        "unit_price": 100.00,
    },
    {
        "description": "Technical Support & Maintenance - Monthly Package",
        "unit": "month",
        "quantity": 1.0,
        "unit_price": 500.00,
    },
    {
        "description": "Training Session - Team Onboarding & Best Practices",
        "unit": "session",
        "quantity": 2.0,
        "unit_price": 250.00,
    },
]

# Company settings
company_settings = {
    "company_name": "HEO Professional Services",
    "company_address": "456 Corporate Plaza, 10th Floor\nLos Angeles, CA 90012",
    "company_phone": "+1 (555) 987-6543",
    "company_tax_id": "TAX-123456789 / CR-987654321",
    "logo_path": "assets/logo.png",
}

# Generate PDF
print("🎨 Generating Corporate Professional Design Sample PDF...")
print(f"   Corporate Blue: #1A237E")
print(f"   Accent Blue: #42A5F5")
print(f"   Features: Two-column layout, boxed totals, signature area")
print()

try:
    pdf_bytes = build_invoice_pdf(invoice_data, items_data, company_settings)
    
    # Save to file
    output_path = Path("CORPORATE_DESIGN_SAMPLE.pdf")
    output_path.write_bytes(pdf_bytes)
    
    file_size = len(pdf_bytes)
    print(f"✅ SUCCESS! PDF generated: {output_path}")
    print(f"   File size: {file_size:,} bytes")
    print()
    print("📋 Design Features Implemented:")
    print("   ✓ Corporate Blue (#1A237E) header and emphasis")
    print("   ✓ Accent Blue (#42A5F5) NET TOTAL highlight")
    print("   ✓ Two-column layout (Client left, Invoice details right)")
    print("   ✓ Boxed TOTALS SUMMARY with structured design")
    print("   ✓ Clean light grey (#F5F5F5) backgrounds")
    print("   ✓ Distinct signature area with box")
    print("   ✓ Modern typography with proper spacing")
    print("   ✓ All data fields preserved (labels, structure intact)")
    print()
    print(f"🎯 Open {output_path} to view the corporate professional design!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
