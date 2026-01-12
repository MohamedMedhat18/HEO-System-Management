"""Dump approximate layout blocks (text + bounding boxes) for page 1.

Usage:
  python tools/pdf_layout_dump.py path/to/file.pdf

This helps compare a reference PDF vs generated output without needing visual rendering.
"""

from __future__ import annotations

import sys
from pathlib import Path

import fitz  # PyMuPDF


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: pdf_layout_dump.py <pdf_path>")
        return 2

    pdf_path = Path(sys.argv[1])
    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        return 2

    doc = fitz.open(pdf_path)
    if doc.page_count < 1:
        print("No pages")
        return 1

    page = doc[0]
    blocks = page.get_text("blocks")  # (x0, y0, x1, y1, text, block_no, block_type)

    print(f"FILE: {pdf_path}")
    print(f"PAGE: 1 size={page.rect.width:.2f}x{page.rect.height:.2f}")
    print("--- BLOCKS (sorted top->bottom, left->right) ---")

    # sort by y0 then x0
    blocks_sorted = sorted(blocks, key=lambda b: (round(b[1], 1), round(b[0], 1)))

    for b in blocks_sorted:
        x0, y0, x1, y1, text, block_no, block_type = b
        cleaned = " ".join((text or "").split())
        if not cleaned:
            continue
        # keep output short
        snippet = cleaned[:200]
        print(f"[{x0:7.2f},{y0:7.2f},{x1:7.2f},{y1:7.2f}] {snippet}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
