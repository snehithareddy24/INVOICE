from unittest.mock import patch

from modules import ai_extractor, database
from modules.duplicate_detector import find_duplicates
from modules.invoice_validator import verify
from modules.pdf_processor import extract_text


def test_ocr_to_storage(documents, tesseract_available, invoice, tmp_path, monkeypatch):
    text, diagnostics = extract_text('invoice.png', documents['png'])
    assert 'INV-100' in text and diagnostics[0]['method'] == 'OCR'
    monkeypatch.setattr(ai_extractor, 'API_KEY', 'test-key')
    with patch.object(ai_extractor.genai, 'Client') as client:
        client.return_value.models.generate_content.return_value.text = invoice.model_dump_json()
        extracted = ai_extractor.extract_invoice(text)
    path = tmp_path / 'pipeline.sqlite3'
    database.initialize(path)
    first = database.save_invoice(extracted, verify(extracted), path=path)
    duplicates = find_duplicates(extracted, database.list_invoices(path))
    assert duplicates == [first]
    second = database.save_invoice(extracted, verify(extracted, duplicates), path=path)
    assert database.get_invoice(second, path) == extracted
    assert database.list_invoices(path)[0]['status'] == 'Potential Duplicate'
