
from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from .db import get_connection


# ---------- Settings ----------

def get_settings() -> Dict[str, Any]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM settings WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    if not row:
        return {}
    return dict(row)


def update_settings(data: Dict[str, Any]) -> None:
    conn = get_connection()
    cur = conn.cursor()
    fields = [
        "company_name",
        "company_address",
        "company_phone",
        "company_email",
        "company_website",
        "company_tax_id",
        "company_cr_number",
        "logo_path",
        "default_currency",
        "default_language",
    ]
    set_clause = ", ".join(f"{f} = ?" for f in fields)
    values = [data.get(f) for f in fields]
    values.append(1)
    cur.execute(f"UPDATE settings SET {set_clause} WHERE id = ?", values)
    conn.commit()
    conn.close()


# ---------- Products ----------

def list_products(search: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        like = f"%{search}%"
        cur.execute(
            """
            SELECT * FROM products
            WHERE name LIKE ? OR sku LIKE ?
            ORDER BY created_at DESC
            """,
            (like, like),
        )
    else:
        cur.execute("SELECT * FROM products ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(product_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_product(data: Dict[str, Any]) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO products (name, sku, item_code, unit, unit_price, quantity_in_stock,
                              description, category, origin, manufacturer, country_of_origin,
                              min_stock_level, qr_code, is_active, last_restocked_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["name"],
            data.get("sku"),
            data.get("item_code"),
            data.get("unit", "pcs"),
            float(data["unit_price"]),
            float(data.get("quantity_in_stock", 0)),
            data.get("description"),
            data.get("category", "General"),
            data.get("origin", "Local"),
            data.get("manufacturer"),
            data.get("country_of_origin"),
            float(data.get("min_stock_level", 100)),
            data.get("qr_code"),
            1 if data.get("is_active", True) else 0,
            data.get("last_restocked_at"),
        ),
    )
    product_id = cur.lastrowid
    conn.commit()
    conn.close()
    return product_id


def update_product(product_id: int, data: Dict[str, Any]) -> None:
    conn = get_connection()
    cur = conn.cursor()
    
    # Build dynamic update query based on provided fields
    fields = []
    values = []
    
    field_mapping = {
        "name": "name",
        "sku": "sku",
        "unit": "unit",
        "unit_price": "unit_price",
        "quantity_in_stock": "quantity_in_stock",
        "description": "description",
        "category": "category",
        "origin": "origin",
        "manufacturer": "manufacturer",
        "country_of_origin": "country_of_origin",
        "min_stock_level": "min_stock_level",
        "is_active": "is_active",
        "last_restocked_at": "last_restocked_at"
    }
    
    for key, db_field in field_mapping.items():
        if key in data:
            fields.append(f"{db_field} = ?")
            if key in ["unit_price", "quantity_in_stock", "min_stock_level"]:
                values.append(float(data[key]))
            elif key == "is_active":
                values.append(1 if data[key] else 0)
            else:
                values.append(data[key])
    
    fields.append("updated_at = datetime('now')")
    values.append(product_id)
    
    query = f"UPDATE products SET {', '.join(fields)} WHERE id = ?"
    
    cur.execute(query, values)
    conn.commit()
    conn.close()


def delete_product(product_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()


# ---------- Clients ----------

def list_clients(search: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        like = f"%{search}%"
        cur.execute(
            """
            SELECT * FROM clients
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY created_at DESC
            """,
            (like, like),
        )
    else:
        cur.execute("SELECT * FROM clients ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_client(client_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_client(data: Dict[str, Any]) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO clients (name, phone, address)
        VALUES (?, ?, ?)
        """,
        (
            data["name"],
            data.get("phone"),
            data.get("address"),
        ),
    )
    client_id = cur.lastrowid
    conn.commit()
    conn.close()
    return client_id


def update_client(client_id: int, data: Dict[str, Any]) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE clients
        SET name = ?, phone = ?, address = ?
        WHERE id = ?
        """,
        (
            data["name"],
            data.get("phone"),
            data.get("address"),
            client_id,
        ),
    )
    conn.commit()
    conn.close()


def delete_client(client_id: int) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()


# ---------- Invoices ----------

def _generate_invoice_number(invoice_id: int) -> str:
    now = datetime.now()
    return f"INV-{now:%Y%m%d}-{invoice_id:05d}"


def create_invoice(
    client_id: Optional[int],
    client_name: str,
    client_phone: str,
    client_address: str,
    items: List[Dict[str, Any]],
    subtotal: float,
    discount: float,
    tax: float,
    total: float,
    currency: str,
    exchange_rate: float,
    language: str,
    notes: Optional[str] = None,
    invoice_type: str = "Quotation Request",
    signature_style: str = "standard",
) -> Dict[str, Any]:
    conn = get_connection()
    cur = conn.cursor()

    items_json = json.dumps(items, ensure_ascii=False)

    cur.execute(
        """
        INSERT INTO invoices (
            client_id, client_name, client_phone, client_address,
            items_json, subtotal, discount, tax, total,
                currency, exchange_rate, status, language, notes, invoice_type, signature_style
        )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?)
        """,
        (
            client_id,
            client_name,
            client_phone,
            client_address,
            items_json,
            float(subtotal),
            float(discount),
            float(tax),
            float(total),
            currency,
            float(exchange_rate),
            language,
            notes,
            invoice_type,
            signature_style,
        ),
    )
    invoice_id = cur.lastrowid
    invoice_number = _generate_invoice_number(invoice_id)

    cur.execute(
        "UPDATE invoices SET invoice_number = ? WHERE id = ?",
        (invoice_number, invoice_id),
    )

    conn.commit()

    cur.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
    row = cur.fetchone()
    conn.close()

    return dict(row)


def list_invoices(search: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        like = f"%{search}%"
        cur.execute(
            """
            SELECT i.*, u.username as created_by_username
            FROM invoices i
            LEFT JOIN users u ON i.agent_id = u.id
            WHERE i.invoice_number LIKE ? OR i.client_name LIKE ?
            ORDER BY i.created_at DESC
            """,
            (like, like),
        )
    else:
        cur.execute("""
            SELECT i.*, u.username as created_by_username
            FROM invoices i
            LEFT JOIN users u ON i.agent_id = u.id
            ORDER BY i.created_at DESC
        """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_invoice(invoice_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def invoice_items_from_row(row: Dict[str, Any]) -> List[Dict[str, Any]]:
    try:
        return json.loads(row["items_json"])
    except Exception:
        return []
