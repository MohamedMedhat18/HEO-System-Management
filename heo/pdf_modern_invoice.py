"""Modern A4 Invoice Template wrapper

This module reuses `invoice_generator.create_invoice_pdf` (the
INV-20251117-0001 design) and adapts it to the app's
`build_invoice_pdf(invoice, items, settings)` interface.

Used for both "Quotation Invoice" and "Commercial Invoice" types.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from invoice_generator import INVOICE_DATA, create_invoice_pdf


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _normalize_date(value: Any) -> str:
    if not value:
        return datetime.now().strftime("%Y-%m-%d")
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")
    s = str(value)
    # Trim common formats like "YYYY-MM-DD HH:MM:SS"
    if "T" in s:
        s = s.split("T", 1)[0]
    if " " in s:
        s = s.split(" ", 1)[0]
    return s


def _map_to_modern_data(invoice: Dict[str, Any], items: List[Dict[str, Any]], settings: Dict[str, Any]) -> Dict[str, Any]:
    """Map app-level invoice/items/settings into INVOICE_DATA structure."""

    data = deepcopy(INVOICE_DATA)

    # ---------------- COMPANY ----------------
    company = data.get("company", {})
    company_name = settings.get("company_name") or company.get("name")
    if company_name:
        company["name"] = company_name

    address = settings.get("company_address") or company.get("address")
    if address:
        company["address"] = address

    phone = settings.get("company_phone") or company.get("phone")
    if phone:
        company["phone"] = phone

    email = settings.get("company_email") or company.get("email")
    if email:
        company["email"] = email

    website = settings.get("company_website") or company.get("website")
    if website:
        company["website"] = website

    logo_path = settings.get("logo_path") or company.get("logo_path")
    if logo_path:
        company["logo_path"] = logo_path

    data["company"] = company

    # ---------------- INVOICE HEADER ----------------
    inv_type = str(invoice.get("invoice_type") or invoice.get("type") or "").strip()
    if not inv_type:
        inv_type = data.get("invoice", {}).get("type", "Invoice")

    inv_number = str(invoice.get("invoice_number") or invoice.get("ref_no") or "").strip()
    inv_date_raw = invoice.get("created_at") or invoice.get("date")
    inv_date = _normalize_date(inv_date_raw)

    modern_invoice = data.get("invoice", {})
    modern_invoice["type"] = inv_type
    modern_invoice["number"] = inv_number or modern_invoice.get("number", "")
    modern_invoice["date"] = inv_date
    data["invoice"] = modern_invoice

    # ---------------- CLIENT ----------------
    client = data.get("client", {})
    client["name"] = str(invoice.get("client_name") or client.get("name") or "").strip()
    client["phone"] = str(invoice.get("client_phone") or client.get("phone") or "").strip()
    client["address"] = str(invoice.get("client_address") or client.get("address") or "").strip()
    data["client"] = client

    # ---------------- ITEMS ----------------
    mapped_items: List[Dict[str, Any]] = []
    for it in items or []:
        qty = _safe_float(it.get("qty") or it.get("quantity"))
        unit_price = _safe_float(it.get("unit_price") or it.get("price"))
        mapped_items.append(
            {
                "code": str(it.get("code") or it.get("item_code") or ""),
                "description": str(it.get("description") or it.get("product_name") or ""),
                "qty": qty,
                "unit_price": unit_price,
            }
        )

    data["items"] = mapped_items

    # ---------------- TOTALS ----------------
    data["subtotal"] = _safe_float(invoice.get("subtotal"), data.get("subtotal", 0.0))
    data["discount"] = _safe_float(invoice.get("discount"), data.get("discount", 0.0))
    data["tax"] = _safe_float(invoice.get("tax"), data.get("tax", 0.0))

    currency = str(invoice.get("currency") or settings.get("currency") or data.get("currency") or "EGP")
    data["currency"] = currency

    # ---------------- SELLER ----------------
    seller_name = settings.get("seller_name") or invoice.get("seller_name") or data.get("seller_name")
    if seller_name:
        data["seller_name"] = seller_name

    seller_date_raw = invoice.get("seller_date") or inv_date_raw
    if seller_date_raw:
        data["seller_date"] = _normalize_date(seller_date_raw)

    return data


def build_invoice_pdf(invoice: Dict[str, Any], items: List[Dict[str, Any]], settings: Dict[str, Any]) -> bytes:
    """App entrypoint: return modern invoice PDF bytes.

    Implementation detail: we generate a real PDF file using
    `invoice_generator.create_invoice_pdf` under `generated_pdfs/`, then
    read its bytes so the Streamlit app can return it as a download.
    """

    # Prepare data for the modern template
    data = _map_to_modern_data(invoice, items, settings)

    # Ensure output directory exists
    out_dir = Path("generated_pdfs")
    out_dir.mkdir(exist_ok=True)

    # Use invoice number in filename when possible
    inv_number = data.get("invoice", {}).get("number") or "modern-invoice"
    safe_number = str(inv_number).replace("/", "-").replace("\\", "-")
    output_path = out_dir / f"{safe_number}_modern.pdf"

    # Generate PDF file using existing generator
    create_invoice_pdf(data, str(output_path))

    # Return bytes for the app
    pdf_bytes = output_path.read_bytes()
    return pdf_bytes
