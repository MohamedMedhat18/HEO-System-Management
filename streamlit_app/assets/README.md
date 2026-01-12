# Assets Directory

This directory contains static assets for the HEO Invoice Management System.

## Logo

Place your company logo as `logo.png` in this directory. The logo will appear on:
- PDF invoices
- System branding (future feature)

**Recommended specifications:**
- Format: PNG with transparency
- Size: 200x80 pixels (or similar aspect ratio)
- Max file size: 500 KB

If no logo is provided, the system will use the company name as text branding.

## Folder Structure

```
assets/
├── logo.png (add your logo here)
├── fonts/
│   ├── Tajawal-Regular.ttf (for Arabic text in PDFs)
│   └── Roboto-Regular.ttf (for English text in PDFs)
└── README.md (this file)
```

## Note

The `fonts/` subdirectory contains fonts used for PDF generation. See `fonts/README.md` for more details.
