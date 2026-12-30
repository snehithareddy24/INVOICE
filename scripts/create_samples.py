"""Generate fictional documents for manual upload testing."""
from pathlib import Path

import fitz
from PIL import Image, ImageFilter


def main():
    folder = Path(__file__).resolve().parents[1] / 'data' / 'sample_documents'
    folder.mkdir(parents=True, exist_ok=True)
    with fitz.open() as document:
        page = document.new_page(width=595, height=842)
        lines = [
            'INVOICE', 'Invoice Number: INV-DEMO-001', 'Invoice Date: 2025-01-15',
            'Due Date: 2025-02-15', 'Vendor: Example Supplies',
            'Vendor Address: 10 Sample Street, Pune',
            'Customer: Sample Office', 'Customer Address: 20 Demo Road, Pune',
            'GSTIN: 27ABCDE1234F1Z5', 'Paper | Qty 2 | Unit 50.00 | Total 100.00',
            'Subtotal: 100.00', 'CGST: 9.00', 'SGST: 9.00', 'Total: 118.00 INR',
        ]
        for index, line in enumerate(lines):
            page.insert_text((45, 60 + index * 34), line, fontsize=16)
        document.save(folder / 'text.pdf')
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
        png = pix.tobytes('png')
    (folder / 'invoice.png').write_bytes(png)
    from io import BytesIO
    with Image.open(BytesIO(png)) as image:
        image.convert('RGB').save(folder / 'invoice.jpg', quality=95)
        image.convert('RGB').save(folder / 'invoice.jpeg', quality=95)
        image.resize((180, 255)).filter(ImageFilter.GaussianBlur(2)).save(folder / 'poor.png')
    with fitz.open() as scanned:
        page = scanned.new_page(width=595, height=842)
        page.insert_image(page.rect, stream=png)
        scanned.save(folder / 'scanned.pdf')
    print(f'Created fictional test documents in {folder}')


if __name__ == '__main__':
    main()
