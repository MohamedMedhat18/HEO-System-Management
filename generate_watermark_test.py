"""
Generate only the watermark test PDF: generated_pdfs/elegant_ledger_commercial_watermark_test.pdf
This script imports heo.pdf_watermark_test.build_invoice_pdf and writes the output.
"""
from pathlib import Path
from heo import pdf_watermark_test

OUT_DIR = Path("generated_pdfs")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_FILE = OUT_DIR / "elegant_ledger_commercial_watermark_test.pdf"

# Minimal sample invoice data used previously in other test runners
invoice = {
    "id": "INV-TEST-000",
    "language": "English",
    "client": {
        "name": "ACME Corp",
        "address": "1 Test St",
        "vat": "123456",
    },
    "date": "2025-12-01",
}

items = [
    {"description": "Service A", "qty": 1, "unit_price": 100.0},
    {"description": "Service B", "qty": 2, "unit_price": 50.0},
]

settings = {"company_name": "HEO Co", "currency": "LE"}

pdf_bytes = pdf_watermark_test.build_invoice_pdf(invoice, items, settings)
with open(OUT_FILE, "wb") as f:
    f.write(pdf_bytes)

print("✅ Watermark test PDF written:", OUT_FILE)
