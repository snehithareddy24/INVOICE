import pytest

from modules.pdf_processor import extract_text


@pytest.mark.parametrize('name,key', [('invoice.png', 'png'), ('invoice.jpg', 'jpeg'), ('invoice.jpeg', 'jpeg')])
def test_image_ocr(documents, tesseract_available, name, key):
    text, debug = extract_text(name, documents[key])
    assert 'INV-100' in text
    assert debug[0]['method'] == 'OCR'


def test_scanned_pdf(documents, tesseract_available):
    text, debug = extract_text('scan.pdf', documents['scanned'])
    assert 'INV-100' in text
    assert debug[0]['method'] == 'OCR'


def test_text_pdf(documents):
    text, debug = extract_text('text.pdf', documents['pdf'])
    assert 'INV-100' in text
    assert debug[0]['method'] == 'Embedded text'


def test_poor_image_is_handled(documents, tesseract_available):
    try:
        text, debug = extract_text('poor.png', documents['poor'])
        assert isinstance(text, str) and debug[0]['method'] == 'OCR'
    except ValueError as exc:
        assert 'text' in str(exc).lower() or 'ocr' in str(exc).lower()


@pytest.mark.parametrize('name,data', [('bad.pdf', b'%PDF-broken'), ('bad.png', b'bad'),
                                        ('bad.txt', b'text'), ('empty.jpg', b'')])
def test_invalid_upload(name, data):
    with pytest.raises(ValueError):
        extract_text(name, data)
