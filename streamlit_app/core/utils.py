"""
Utility functions for HEO Invoice Management System
"""

from datetime import datetime
from typing import Any, Union
import re


def format_date(date_str: str, output_format: str = "%Y-%m-%d") -> str:
    """
    Format date string to specified format
    
    Args:
        date_str: Input date string
        output_format: Desired output format
    
    Returns:
        Formatted date string
    """
    if not date_str:
        return ""
    
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime(output_format)
    except:
        return date_str


def format_datetime(dt: Union[str, datetime], output_format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime to string
    
    Args:
        dt: Datetime object or ISO string
        output_format: Desired output format
    
    Returns:
        Formatted datetime string
    """
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt)
        except:
            return dt
    
    if isinstance(dt, datetime):
        return dt.strftime(output_format)
    
    return str(dt)


def format_currency(amount: float, currency: str = "USD", decimals: int = 2) -> str:
    """
    Format amount as currency
    
    Args:
        amount: Amount to format
        currency: Currency code
        decimals: Number of decimal places
    
    Returns:
        Formatted currency string
    """
    currency_symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'JPY': '¥',
        'SAR': 'ر.س',
        'AED': 'د.إ',
        'EGP': 'ج.م'
    }
    
    symbol = currency_symbols.get(currency, currency)
    formatted = f"{amount:,.{decimals}f}"
    
    # For Arabic currencies, put symbol after number
    if currency in ['SAR', 'AED', 'EGP']:
        return f"{formatted} {symbol}"
    else:
        return f"{symbol}{formatted}"


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format
    
    Args:
        phone: Phone number string
    
    Returns:
        True if valid
    """
    if not phone:
        return True  # Optional field
    
    # Remove spaces and dashes
    phone_clean = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    
    # Check if it contains only digits and + sign
    pattern = r'^\+?[\d]{8,15}$'
    return bool(re.match(pattern, phone_clean))


def validate_email(email: str) -> bool:
    """
    Validate email format
    
    Args:
        email: Email address
    
    Returns:
        True if valid
    """
    if not email:
        return True  # Optional field
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate text to max length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
    
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def calculate_percentage(part: float, total: float) -> float:
    """
    Calculate percentage
    
    Args:
        part: Part value
        total: Total value
    
    Returns:
        Percentage value
    """
    if total == 0:
        return 0.0
    
    return (part / total) * 100


def safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely convert value to float
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
    
    Returns:
        Float value
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value: Any, default: int = 0) -> int:
    """
    Safely convert value to int
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
    
    Returns:
        Integer value
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def get_status_color(status: str) -> str:
    """
    Get color for status
    
    Args:
        status: Status value
    
    Returns:
        Color hex code
    """
    colors = {
        'Pending': '#FF6A3D',     # Orange
        'Paid': '#00C17C',        # Green
        'Cancelled': '#DC3545',   # Red
        'Draft': '#6C757D'        # Gray
    }
    return colors.get(status, '#6C757D')


def get_status_badge_html(status: str) -> str:
    """
    Get HTML for status badge
    
    Args:
        status: Status value
    
    Returns:
        HTML string for badge
    """
    color = get_status_color(status)
    return f"""
        <span style="
            background-color: {color};
            color: white;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 500;
            display: inline-block;
        ">{status}</span>
    """


def clean_string(text: str) -> str:
    """
    Clean string by removing extra whitespace
    
    Args:
        text: Input text
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def generate_sku(name: str, counter: int = 1) -> str:
    """
    Generate SKU from product name
    
    Args:
        name: Product name
        counter: Counter for uniqueness
    
    Returns:
        Generated SKU
    """
    if not name:
        return f"SKU-{counter:04d}"
    
    # Take first 3 characters of each word
    words = name.upper().split()[:3]
    prefix = ''.join(word[:3] for word in words)
    
    return f"{prefix}-{counter:04d}"
