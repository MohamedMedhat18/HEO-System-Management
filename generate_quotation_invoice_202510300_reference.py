"""Example script: generate Quotation Request invoice 202510300

- Uses the legacy/reference HEO Quotation layout (dark blue header,
  medium-blue title bar, watermark HEO in the center) implemented in
  heo/pdf_quotation.py.
- Fills it with sample data matching your requested client + document
  info for invoice 202510300.

Adjust the item quantities, unit prices, and totals to the real
numbers, then run this script to regenerate the exact-layout PDF.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from heo.pdf_quotation import generate_quotation_pdf


def build_example_invoice_data() -> dict:
    """Build example invoice_data for Quotation 202510300.

    You should update quantities, unit prices, and totals to match the
    real values from your system; this is just a structural example.
    """

    return {
        "client_name": "El Fagr For Medical Devices",
        # If you have a separate client_ref value, put it here;
        # otherwise keeping it empty makes layout identical to reference.
        "client_ref": "",
        # Reference date for this quotation
        "date": datetime(2025, 10, 25, 0, 0, 0),
        # Your requested number
        "ref_no": "202510300",
        "currency": "EGP",
        # Table items: update description/quantity/unit_price/total
        "items": [
            {
                "code": "FOF_02",
                "description": "Item FOF_02",  # TODO: exact description
                "quantity": 1.00,
                "unit_price": 0.00,
                "total": 0.00,
            },
            {
                "code": "PST_01",
                "description": "Item PST_01",  # middle item (update as needed)
                "quantity": 1.00,
                "unit_price": 0.00,
                "total": 0.00,
            },
            {
                "code": "FVR_05",
                "description": "Item FVR_05",  # TODO: exact description
                "quantity": 1.00,
                "unit_price": 0.00,
                "total": 0.00,
            },
        ],
        # Totals: set to real financial values
        "sub_total": 0.00,
        "sales_tax_pct": 0.0,
        "sales_tax": 0.00,
        "discount_pct": 0.0,
        "discount": 0.00,
        "net_total": 0.00,
        # What appears after amounts in totals boxes
        "amount_suffix": "EGP",
    }


def main() -> None:
    invoice_data = build_example_invoice_data()

    output_dir = Path("generated_pdfs")
    output_dir.mkdir(exist_ok=True)

    output_path = output_dir / "Quotation_Invoice_202510300_reference.pdf"

    generate_quotation_pdf(str(output_path), invoice_data)

    print(f"PDF generated successfully: {output_path}")
    print(f"Size: {output_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
