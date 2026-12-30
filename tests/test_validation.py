from modules.duplicate_detector import find_duplicates
from modules.invoice_validator import verify
from modules.models import Invoice


def test_valid(invoice):
    assert verify(invoice).status == 'Passed'


def test_missing_fields():
    result = verify(Invoice())
    assert result.status == 'Needs Review'
    assert any('invoice number' in w for w in result.warnings)


def test_wrong_total(invoice):
    invoice.total = 120
    assert any('Total differs' in w for w in verify(invoice).warnings)


def test_duplicate(invoice):
    rows = [{'id': 3, 'invoice_number': ' inv-100 ', 'vendor_name': 'EXAMPLE SUPPLIES'}]
    assert find_duplicates(invoice, rows) == [3]
    assert find_duplicates(invoice, rows, exclude_id=3) == []
    assert verify(invoice, [3]).status == 'Potential Duplicate'


def test_invalid_date(invoice):
    invoice.invoice_date = '2025-02-30'
    assert verify(invoice).status == 'Needs Review'
