"""
Invoice Number Generator
Format: INV-YYYYMMDD-XXXX
Example: INV-20240115-0001
"""

from datetime import datetime
from typing import Optional
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "heo_database.db"


def generate_invoice_number(date: Optional[datetime] = None) -> str:
    """
    Generate unique invoice number in format: INV-YYYYMMDD-XXXX
    
    Args:
        date: Date for invoice (defaults to today)
    
    Returns:
        Unique invoice number string
    """
    if date is None:
        date = datetime.now()
    
    # Format date part
    date_str = date.strftime("%Y%m%d")
    prefix = f"INV-{date_str}"
    
    # Get next sequence number for this date
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    
    # Find highest sequence number for this date
    cursor.execute("""
        SELECT invoice_number FROM invoices 
        WHERE invoice_number LIKE ?
        ORDER BY invoice_number DESC
        LIMIT 1
    """, (f"{prefix}-%",))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        # Extract sequence number and increment
        last_number = row[0]
        last_seq = int(last_number.split('-')[-1])
        next_seq = last_seq + 1
    else:
        # First invoice for this date
        next_seq = 1
    
    # Format with 4 digits
    invoice_number = f"{prefix}-{next_seq:04d}"
    
    return invoice_number


def validate_invoice_number(invoice_number: str) -> bool:
    """
    Validate invoice number format
    
    Args:
        invoice_number: Invoice number to validate
    
    Returns:
        True if valid format
    """
    if not invoice_number:
        return False
    
    parts = invoice_number.split('-')
    if len(parts) != 3:
        return False
    
    prefix, date_str, seq = parts
    
    # Check prefix
    if prefix != "INV":
        return False
    
    # Check date (8 digits)
    if len(date_str) != 8 or not date_str.isdigit():
        return False
    
    # Check sequence (4 digits)
    if len(seq) != 4 or not seq.isdigit():
        return False
    
    return True


def parse_invoice_number(invoice_number: str) -> dict:
    """
    Parse invoice number into components
    
    Args:
        invoice_number: Invoice number to parse
    
    Returns:
        Dict with prefix, date, and sequence
    """
    if not validate_invoice_number(invoice_number):
        return {}
    
    parts = invoice_number.split('-')
    date_str = parts[1]
    
    return {
        'prefix': parts[0],
        'date': datetime.strptime(date_str, "%Y%m%d"),
        'date_str': date_str,
        'sequence': int(parts[2]),
        'full_number': invoice_number
    }
