#!/usr/bin/env python3
"""
Quick Start Guide - Enhanced Professional PDF Generation

This guide shows how to use the improved PDF generation system
with NET TOTAL visibility fix, professional header/footer backgrounds.
"""

from pathlib import Path
from heo import db, pdf

def generate_sample_invoice_pdf():
    """
    Example: Generate a professional invoice PDF
    Shows all the enhancements in action
    """
    
    # Initialize database
    db.init_db()
    
    # Sample invoice data
    invoice = {
        "invoice_type": "Commercial Invoice",
        "invoice_number": "INV-2024-12-22-001",
        "created_at": "2024-12-22",
        "language": "English",
        "currency": "USD",
        "client_name": "ABC Corporation",
        "client_phone": "+1 (555) 987-6543",
        "client_address": "123 Main Street, New York, NY 10001",
        "created_by": 1,
        "created_by_name": "John Smith",
        "seller_name": "EL HEKMA ENGINEERING OFFICE",
        "subtotal": 10000.00,
        "discount": 1000.00,
        "tax": 900.00,
        "total": 9900.00,
        "notes": "Payment terms: Net 30 days. Thank you for your business!",
    }
    
    # Items detail
    items = [
        {
            "description": "Engineering Consulting - Phase 1",
            "unit": "Hour",
            "quantity": 80,
            "unit_price": 100.00,
        },
        {
            "description": "System Implementation & Training",
            "unit": "Day",
            "quantity": 10,
            "unit_price": 150.00,
        },
        {
            "description": "Post-Implementation Support (Monthly)",
            "unit": "Month",
            "quantity": 3,
            "unit_price": 500.00,
        },
    ]
    
    # Company settings
    settings = {
        "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
        "company_address": "Cairo, Egypt",
        "company_phone": "+20 (2) 2795-3333",
        "company_tax_id": "Tax ID: EG100123456789",
        "logo_path": "assets/logo.png",
    }
    
    # Generate PDF
    print("📄 Generating Professional Invoice PDF...")
    print("   - NET TOTAL: Enhanced visibility (Dark Blue, 16pt)")
    print("   - Header: Professional Blue Background")
    print("   - Footer: Professional Blue Background")
    print()
    
    try:
        pdf_bytes = pdf.build_invoice_pdf(invoice, items, settings)
        
        # Save to file
        output_file = Path("generated_pdfs") / "sample_professional_invoice.pdf"
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, "wb") as f:
            f.write(pdf_bytes)
        
        print(f"✅ SUCCESS!")
        print(f"   File: {output_file}")
        print(f"   Size: {len(pdf_bytes) / 1024:.2f} KB")
        print()
        print("🎨 Design Features:")
        print("   ✓ NET TOTAL clearly visible")
        print("   ✓ Professional header with blue background")
        print("   ✓ Professional footer with company info")
        print("   ✓ Modern color scheme")
        print("   ✓ Excellent contrast and readability")
        
        return output_file
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_sample_quotation_pdf():
    """
    Example: Generate a professional quotation PDF
    """
    
    db.init_db()
    
    # Sample quotation data
    quotation = {
        "invoice_type": "Quotation Request",
        "invoice_number": "QT-2024-12-22-001",
        "created_at": "2024-12-22",
        "language": "English",
        "currency": "EGP",
        "client_name": "XYZ Manufacturing Ltd.",
        "client_phone": "+20 (1) 0123-456789",
        "client_address": "Giza Industrial Zone, Cairo",
        "created_by": 1,
        "created_by_name": "Jane Doe",
        "seller_name": "EL HEKMA ENGINEERING OFFICE",
        "subtotal": 25000.00,
        "discount": 2500.00,
        "tax": 2025.00,
        "total": 24525.00,
        "notes": "This quotation is valid for 30 days from the date above. Please confirm before proceeding.",
    }
    
    items = [
        {
            "description": "Industrial Equipment Supply & Installation",
            "unit": "Set",
            "quantity": 1,
            "unit_price": 20000.00,
        },
        {
            "description": "Technical Training & Documentation",
            "unit": "Package",
            "quantity": 1,
            "unit_price": 5000.00,
        },
    ]
    
    settings = {
        "company_name": "EL HEKMA ENGINEERING OFFICE Co.",
        "company_address": "Cairo, Egypt",
        "company_phone": "+20 (2) 2795-3333",
        "company_tax_id": "Tax ID: EG100123456789",
        "logo_path": "assets/logo.png",
    }
    
    print("📋 Generating Professional Quotation PDF...")
    
    try:
        pdf_bytes = pdf.build_invoice_pdf(quotation, items, settings)
        
        output_file = Path("generated_pdfs") / "sample_professional_quotation.pdf"
        output_file.parent.mkdir(exist_ok=True)
        
        with open(output_file, "wb") as f:
            f.write(pdf_bytes)
        
        print(f"✅ Quotation PDF Generated!")
        print(f"   File: {output_file}")
        print(f"   Size: {len(pdf_bytes) / 1024:.2f} KB")
        
        return output_file
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return None


def main():
    """Main demonstration"""
    print("=" * 60)
    print("🎨 ENHANCED PROFESSIONAL PDF GENERATION SYSTEM")
    print("=" * 60)
    print()
    
    # Generate samples
    invoice_file = generate_sample_invoice_pdf()
    print()
    print("-" * 60)
    print()
    quotation_file = generate_sample_quotation_pdf()
    
    print()
    print("=" * 60)
    print("✨ COMPLETE!")
    print("=" * 60)
    print()
    print("📂 Generated PDFs:")
    if invoice_file:
        print(f"   1. {invoice_file}")
    if quotation_file:
        print(f"   2. {quotation_file}")
    print()
    print("💡 Features of the Enhanced PDF System:")
    print("   • NET TOTAL: Highly visible (Dark Blue, Large Font)")
    print("   • Header: Professional Blue Background")
    print("   • Footer: Professional Blue Background")
    print("   • Colors: Modern corporate palette")
    print("   • Languages: Full English & Arabic support")
    print()
    print("🚀 Ready to use in production!")


if __name__ == "__main__":
    main()
