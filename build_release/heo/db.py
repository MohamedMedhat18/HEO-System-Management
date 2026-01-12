
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path("heo.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()
    cur = conn.cursor()

    # Products table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            sku TEXT,
            unit TEXT,
            unit_price REAL NOT NULL,
            quantity_in_stock REAL NOT NULL DEFAULT 0,
            description TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        )
        """
    )

    # Clients table (NO email)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """
    )

    # Invoices table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE,
            client_id INTEGER,
            client_name TEXT NOT NULL,
            client_phone TEXT,
            client_address TEXT,
            items_json TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL DEFAULT 0,
            tax REAL NOT NULL DEFAULT 0,
            total REAL NOT NULL,
            currency TEXT NOT NULL DEFAULT 'USD',
            exchange_rate REAL NOT NULL DEFAULT 1.0,
            status TEXT NOT NULL DEFAULT 'Pending',
            language TEXT NOT NULL DEFAULT 'English',
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (client_id) REFERENCES clients(id)
        )
        """
    )

    # Settings table (single row: id = 1)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            company_name TEXT,
            company_address TEXT,
            company_phone TEXT,
            company_tax_id TEXT,
            logo_path TEXT,
            default_currency TEXT DEFAULT 'USD',
            default_language TEXT DEFAULT 'English'
        )
        """
    )

    # Ensure single settings row exists
    cur.execute("SELECT COUNT(*) as c FROM settings WHERE id = 1")
    row = cur.fetchone()
    if row["c"] == 0:
        cur.execute(
            """
            INSERT INTO settings (id, company_name, company_address, company_phone,
                                  company_tax_id, logo_path, default_currency, default_language)
            VALUES (1, 'HEO Company', 'Address here', '+0000000000',
                    'TAX-0000', 'assets/logo.png', 'USD', 'English')
            """
        )

    # Add status management columns if missing
    _add_status_management_columns()
    
    # Add invoice_type column if missing
    _add_invoice_type_column()
    
    conn.commit()
    conn.close()


def _add_status_management_columns() -> None:
    """Add status management columns to invoices table."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check existing columns
    cur.execute("PRAGMA table_info(invoices)")
    existing_columns = {row["name"] for row in cur.fetchall()}
    
    # Columns to add for status management
    new_columns = {
        "status_locked": "INTEGER DEFAULT 0",
        "status_changed_at": "TEXT",
        "status_change_source": "TEXT"
    }
    
    for column_name, column_def in new_columns.items():
        if column_name not in existing_columns:
            try:
                cur.execute(f"ALTER TABLE invoices ADD COLUMN {column_name} {column_def}")
                print(f"✓ Added column: {column_name}")
            except Exception as e:
                print(f"✗ Could not add column {column_name}: {e}")
    
    conn.commit()
    conn.close()


def _add_invoice_type_column() -> None:
    """Add invoice_type column to invoices table."""
    conn = get_connection()
    cur = conn.cursor()
    
    # Check existing columns
    cur.execute("PRAGMA table_info(invoices)")
    existing_columns = {row["name"] for row in cur.fetchall()}
    
    if "invoice_type" not in existing_columns:
        try:
            cur.execute("ALTER TABLE invoices ADD COLUMN invoice_type TEXT DEFAULT 'Quotation Request'")
            print("✓ Added column: invoice_type")
        except Exception as e:
            print(f"✗ Could not add column invoice_type: {e}")
    
    conn.commit()
    conn.close()

