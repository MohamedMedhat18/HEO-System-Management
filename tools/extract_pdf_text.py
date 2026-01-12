from pathlib import Path
from PyPDF2 import PdfReader
import sys
p=Path(sys.argv[1])
reader=PdfReader(str(p))
print('Pages:', len(reader.pages))
text = reader.pages[0].extract_text() or ''
print('\n--- PAGE 1 TEXT START ---\n')
print(text[:4000])
print('\n--- PAGE 1 TEXT END ---\n')
