from io import BytesIO
import shutil

import fitz
from PIL import Image, ImageFilter
import pytest

from modules.models import Invoice
from utils.config import TESSERACT_CMD


@pytest.fixture
def invoice():
    return Invoice(invoice_number='INV-100', invoice_date='2025-01-15',
                   vendor_name='Example Supplies', customer_name='Sample Office',
                   gstin='27ABCDE1234F1Z5', subtotal=100, cgst=9, sgst=9,
                   total=118, currency='INR')


@pytest.fixture
def documents():
    # Fictional documents generated in memory for repeatable OCR tests.
    with fitz.open() as doc:
        page = doc.new_page(width=595, height=842)
        lines = ['INVOICE', 'Invoice Number: INV-100', 'Date: 2025-01-15',
                 'Vendor: Example Supplies', 'Customer: Sample Office',
                 'Subtotal: 100.00', 'Total: 118.00 INR']
        for index, line in enumerate(lines):
            page.insert_text((45, 70 + index * 38), line, fontsize=20)
        pdf = doc.tobytes()
        png = page.get_pixmap(matrix=fitz.Matrix(2, 2)).tobytes('png')
    image = Image.open(BytesIO(png)).convert('RGB')
    jpeg = BytesIO()
    image.save(jpeg, format='JPEG', quality=95)
    poor = BytesIO()
    image.resize((180, 255)).filter(ImageFilter.GaussianBlur(2)).save(poor, format='PNG')
    with fitz.open() as scanned:
        page = scanned.new_page(width=595, height=842)
        page.insert_image(page.rect, stream=png)
        scanned_pdf = scanned.tobytes()
    return {'pdf': pdf, 'png': png, 'jpeg': jpeg.getvalue(), 'scanned': scanned_pdf, 'poor': poor.getvalue()}


@pytest.fixture
def tesseract_available():
    import os
    if not (TESSERACT_CMD and os.path.isfile(TESSERACT_CMD)) and not shutil.which('tesseract'):
        pytest.skip('Tesseract executable is not installed or configured')
