import importlib
from pathlib import Path

# import db and ensure initialized
from heo import db

db.init_db()

# import module directly to ensure we use heo.pdf implementation
pdf_mod = importlib.import_module('heo.pdf')

invoice = {
    "invoice_type": "Commercial Invoice",
    "invoice_number": "INV-PDF-TEST-001",
    "created_at": "2025-12-26",
    "language": "English",
    "currency": "USD",
    "client_name": "PDF Test",
    "subtotal": 15000.00,
    "discount": 0.00,
    "tax": 0.00,
    "total": 15000.00,
}

items = [
    {"description": "Training & Support - Monthly Subscription", "quantity": 3.00, "unit_price": 1200.00},
]

settings = {
    "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
    "company_address": "Cairo, Egypt",
    "company_phone": "+20 (2) XXXX-XXXX",
    "company_tax_id": "Tax ID: 123456789",
    "logo_path": "assets/logo.png",
}

output_path = Path("generated_pdfs") / "elegant_ledger_commercial_final.pdf"
output_path.parent.mkdir(exist_ok=True)

print("Generating final PDF using heo.pdf module...")
pdf_bytes = pdf_mod.build_invoice_pdf(invoice, items, settings)
with open(output_path, "wb") as f:
    f.write(pdf_bytes)
print(f"Wrote: {output_path} ({len(pdf_bytes)/1024:.2f} KB)")