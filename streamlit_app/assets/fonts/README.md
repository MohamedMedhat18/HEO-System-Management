# Fonts Directory

This directory should contain the fonts used for PDF generation with proper Arabic and English text support.

## Required Fonts

### 1. Tajawal (Arabic Font)
- **File:** `Tajawal-Regular.ttf`
- **Purpose:** Arabic text in PDF invoices
- **Download:** https://fonts.google.com/specimen/Tajawal
- **License:** Open Font License

### 2. Roboto (English Font)
- **File:** `Roboto-Regular.ttf`
- **Purpose:** English text in PDF invoices
- **Download:** https://fonts.google.com/specimen/Roboto
- **License:** Apache License 2.0

## Installation Instructions

1. Download the fonts from the links above
2. Extract the font files
3. Copy the `.ttf` files to this directory:
   - `Tajawal-Regular.ttf`
   - `Roboto-Regular.ttf`

## Optional Variants

You can also add additional variants for better typography:
- `Tajawal-Bold.ttf` (for bold Arabic text)
- `Roboto-Bold.ttf` (for bold English text)
- `Roboto-Italic.ttf` (for italic English text)

## Fallback Behavior

If these fonts are not available, the PDF generator will fall back to Helvetica (built-in PDF font), which:
- ✅ Works for English text
- ❌ Does NOT support Arabic text properly

**Important:** For proper Arabic text rendering, you MUST install the Tajawal font.

## File Structure

```
fonts/
├── Tajawal-Regular.ttf (required for Arabic)
├── Roboto-Regular.ttf (recommended for English)
└── README.md (this file)
```

## Testing

After adding fonts, test PDF generation by:
1. Creating a test invoice
2. Generating the PDF
3. Checking that Arabic text displays correctly (if using Arabic)

## License Information

- **Tajawal:** SIL Open Font License 1.1
- **Roboto:** Apache License 2.0

Both fonts are free for commercial use.
