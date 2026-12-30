from unittest.mock import patch

import pytest

from modules import ai_extractor


def test_missing_key(monkeypatch):
    monkeypatch.setattr(ai_extractor, 'API_KEY', '')
    with pytest.raises(ValueError, match='configured'):
        ai_extractor.extract_invoice('Invoice text')


def test_invalid_response(monkeypatch):
    monkeypatch.setattr(ai_extractor, 'API_KEY', 'test-key')
    with patch.object(ai_extractor.genai, 'Client') as client:
        client.return_value.models.generate_content.return_value.text = '{bad'
        with pytest.raises(ValueError, match='invalid invoice data'):
            ai_extractor.extract_invoice('Invoice text')


def test_valid_response(monkeypatch, invoice):
    monkeypatch.setattr(ai_extractor, 'API_KEY', 'test-key')
    with patch.object(ai_extractor.genai, 'Client') as client:
        client.return_value.models.generate_content.return_value.text = invoice.model_dump_json()
        assert ai_extractor.extract_invoice('Invoice text') == invoice
