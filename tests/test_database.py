from modules import database as db
from modules.invoice_validator import verify
from modules.models import LineItem


def test_lifecycle(tmp_path, invoice):
    path = tmp_path / 'test.sqlite3'
    db.initialize(path)
    invoice.line_items = [LineItem(description='Paper', quantity=1, unit_price=100, tax=18, line_total=118)]
    ident = db.save_invoice(invoice, verify(invoice), path=path)
    assert db.get_invoice(ident, path) == invoice
    assert len(db.list_invoices(path)) == 1
    invoice.total = 120
    db.save_invoice(invoice, verify(invoice), ident, path)
    assert db.list_invoices(path)[0]['status'] == 'Needs Review'
    with db.connection(path) as conn:
        assert conn.execute('SELECT COUNT(*) FROM verification_results').fetchone()[0] == 2
        assert conn.execute('SELECT COUNT(*) FROM line_items').fetchone()[0] == 1
    db.delete_invoice(ident, path)
    assert db.list_invoices(path) == []
