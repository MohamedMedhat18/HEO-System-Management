"""
Data models for HEO Invoice Management System
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Client:
    """Client model"""
    id: Optional[int] = None
    name: str = ""
    phone: str = ""
    address: str = ""
    created_at: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Client':
        """Create from dictionary"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
            created_at=data.get('created_at')
        )


@dataclass
class Product:
    """Product model"""
    id: Optional[int] = None
    name: str = ""
    sku: str = ""
    unit: str = "pcs"
    price: float = 0.0
    quantity_in_stock: float = 0.0
    description: str = ""
    created_at: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'sku': self.sku,
            'unit': self.unit,
            'price': self.price,
            'quantity_in_stock': self.quantity_in_stock,
            'description': self.description,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Product':
        """Create from dictionary"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            sku=data.get('sku', ''),
            unit=data.get('unit', 'pcs'),
            price=float(data.get('price', 0.0)),
            quantity_in_stock=float(data.get('quantity_in_stock', 0.0)),
            description=data.get('description', ''),
            created_at=data.get('created_at')
        )


@dataclass
class InvoiceItem:
    """Invoice line item"""
    product_id: int
    product_name: str
    unit: str
    quantity: float
    unit_price: float
    total: float
    description: str = ""
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'product_id': self.product_id,
            'product_name': self.product_name,
            'unit': self.unit,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total': self.total,
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'InvoiceItem':
        """Create from dictionary"""
        return cls(
            product_id=data.get('product_id', 0),
            product_name=data.get('product_name', ''),
            unit=data.get('unit', 'pcs'),
            quantity=float(data.get('quantity', 0.0)),
            unit_price=float(data.get('unit_price', 0.0)),
            total=float(data.get('total', 0.0)),
            description=data.get('description', '')
        )


@dataclass
class Invoice:
    """Invoice model"""
    id: Optional[int] = None
    invoice_number: str = ""
    client_id: Optional[int] = None
    items: List[InvoiceItem] = field(default_factory=list)
    subtotal: float = 0.0
    tax: float = 0.0
    discount: float = 0.0
    total: float = 0.0
    currency: str = "USD"
    status: str = "Pending"
    invoice_date: Optional[str] = None
    updated_at: Optional[str] = None
    notes: str = ""
    pdf_path: str = ""
    
    def calculate_totals(self):
        """Calculate subtotal, tax, and total"""
        self.subtotal = sum(item.total for item in self.items)
        tax_amount = (self.subtotal * self.tax) / 100
        discount_amount = (self.subtotal * self.discount) / 100
        self.total = self.subtotal + tax_amount - discount_amount
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'invoice_number': self.invoice_number,
            'client_id': self.client_id,
            'items': [item.to_dict() for item in self.items],
            'subtotal': self.subtotal,
            'tax': self.tax,
            'discount': self.discount,
            'total': self.total,
            'currency': self.currency,
            'status': self.status,
            'invoice_date': self.invoice_date,
            'updated_at': self.updated_at,
            'notes': self.notes,
            'pdf_path': self.pdf_path
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Invoice':
        """Create from dictionary"""
        items = [InvoiceItem.from_dict(item) for item in data.get('items', [])]
        return cls(
            id=data.get('id'),
            invoice_number=data.get('invoice_number', ''),
            client_id=data.get('client_id'),
            items=items,
            subtotal=float(data.get('subtotal', 0.0)),
            tax=float(data.get('tax', 0.0)),
            discount=float(data.get('discount', 0.0)),
            total=float(data.get('total', 0.0)),
            currency=data.get('currency', 'USD'),
            status=data.get('status', 'Pending'),
            invoice_date=data.get('invoice_date'),
            updated_at=data.get('updated_at'),
            notes=data.get('notes', ''),
            pdf_path=data.get('pdf_path', '')
        )


@dataclass
class Settings:
    """System settings model"""
    id: int = 1
    company_name: str = "EL HEKMA ENGINEERING OFFICE Co."
    company_address: str = ""
    company_phone: str = ""
    company_tax_id: str = ""
    default_currency: str = "USD"
    logo_path: str = "assets/logo.png"
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'company_name': self.company_name,
            'company_address': self.company_address,
            'company_phone': self.company_phone,
            'company_tax_id': self.company_tax_id,
            'default_currency': self.default_currency,
            'logo_path': self.logo_path
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Settings':
        """Create from dictionary"""
        return cls(
            id=data.get('id', 1),
            company_name=data.get('company_name', 'EL HEKMA ENGINEERING OFFICE Co.'),
            company_address=data.get('company_address', ''),
            company_phone=data.get('company_phone', ''),
            company_tax_id=data.get('company_tax_id', ''),
            default_currency=data.get('default_currency', 'USD'),
            logo_path=data.get('logo_path', 'assets/logo.png')
        )
