"""
Test script to generate a sample PDF showing the modern design
"""

from heo import logic, pdf
from datetime import datetime

# Create test data
test_invoice = {
    "id": 999,
    "invoice_number": "INV-20251129-00001",
    "invoice_type": "Commercial Invoice",
    "client_name": "Sample Client Company",
    "client_phone": "+1 (555) 123-4567",
    "client_address": "123 Business Street, Suite 100\nNew York, NY 10001",
    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "currency": "USD",
    "subtotal": 5500.00,
    "discount": 500.00,
    "tax": 450.00,
    "total": 5450.00,
    "notes": "Payment due within 30 days. Thank you for your business!",
    "status": "Pending",
    "language": "English"
}

test_items = [
    {
        "description": "Professional Web Development Services",
        "unit": "hours",
        "quantity": 40,
        "unit_price": 75.00
    },
    {
        "description": "UI/UX Design Consultation",
        "unit": "hours",
        "quantity": 20,
        "unit_price": 85.00
    },
    {
        "description": "Database Setup & Configuration",
        "unit": "project",
        "quantity": 1,
        "unit_price": 1200.00
    },
    {
        "description": "Annual Support & Maintenance",
        "unit": "year",
        "quantity": 1,
        "unit_price": 600.00
    }
]

test_settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
    "company_address": "123 Engineering Plaza, Tech District\nCity, State 12345",
    "company_phone": "+1 (555) 987-6543",
    "company_tax_id": "TAX-123456789",
    "logo_path": "assets/logo.png"
}

# Generate PDF
print("Generating modern PDF design sample...")
pdf_bytes = pdf.build_invoice_pdf(test_invoice, test_items, test_settings)

# Save to file
output_file = "MODERN_DESIGN_SAMPLE.pdf"
with open(output_file, "wb") as f:
    f.write(pdf_bytes)

print(f"✓ PDF generated successfully: {output_file}")
print(f"✓ File size: {len(pdf_bytes):,} bytes")
print("\nModern Design Features Applied:")
print("  • Deep charcoal blue headers (#1a2332)")
print("  • Professional accent blue (#2c5aa0)")
print("  • Soft backgrounds with alternating rows")
print("  • Clean typography with improved spacing")
print("  • Subtle light grey borders")
print("  • Prominent Grand Total with blue background")
print("  • Enhanced visual hierarchy")
print("\nOpen the PDF to see the modern, professional design!")
