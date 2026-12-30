import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from modules.models import Invoice, Verification
from utils.config import DB_PATH


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


@contextmanager
def connection(path=None):
    target = path or DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def initialize(path=None):
    with connection(path) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS invoices (
          id INTEGER PRIMARY KEY, invoice_number TEXT, vendor_name TEXT,
          invoice_date TEXT, total REAL, currency TEXT, status TEXT NOT NULL,
          details TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS line_items (
          id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
          position INTEGER NOT NULL, description TEXT, quantity REAL, unit_price REAL,
          tax REAL, line_total REAL
        );
        CREATE TABLE IF NOT EXISTS verification_results (
          id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
          status TEXT NOT NULL, warnings TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS processing_history (
          id INTEGER PRIMARY KEY, invoice_id INTEGER REFERENCES invoices(id) ON DELETE CASCADE,
          event TEXT NOT NULL, created_at TEXT NOT NULL
        );
        """)


def list_invoices(path=None) -> list[dict]:
    with connection(path) as conn:
        return [dict(row) for row in conn.execute(
            'SELECT id, invoice_number, vendor_name, invoice_date, total, currency, status, created_at FROM invoices ORDER BY id DESC')]


def get_invoice(invoice_id: int, path=None) -> Invoice:
    with connection(path) as conn:
        row = conn.execute('SELECT details FROM invoices WHERE id = ?', (invoice_id,)).fetchone()
        if row is None:
            raise ValueError('Invoice no longer exists.')
        return Invoice.model_validate_json(row['details'])


def save_invoice(invoice: Invoice, result: Verification, invoice_id=None, path=None) -> int:
    import json
    stamp = now()
    values = (invoice.invoice_number, invoice.vendor_name, invoice.invoice_date,
              invoice.total, invoice.currency, result.status, invoice.model_dump_json())
    with connection(path) as conn:
        if invoice_id is None:
            cursor = conn.execute("""INSERT INTO invoices
                (invoice_number,vendor_name,invoice_date,total,currency,status,details,created_at,updated_at)
                VALUES (?,?,?,?,?,?,?,?,?)""", (*values, stamp, stamp))
            invoice_id = cursor.lastrowid
            event = 'Extracted and verified'
        else:
            cursor = conn.execute("""UPDATE invoices SET invoice_number=?,vendor_name=?,invoice_date=?,
                total=?,currency=?,status=?,details=?,updated_at=? WHERE id=?""", (*values, stamp, invoice_id))
            if cursor.rowcount != 1:
                raise ValueError('Invoice no longer exists.')
            conn.execute('DELETE FROM line_items WHERE invoice_id=?', (invoice_id,))
            event = 'Edited and re-verified'
        for position, item in enumerate(invoice.line_items):
            conn.execute("""INSERT INTO line_items
                (invoice_id,position,description,quantity,unit_price,tax,line_total) VALUES (?,?,?,?,?,?,?)""",
                         (invoice_id, position, item.description, item.quantity, item.unit_price, item.tax, item.line_total))
        conn.execute('INSERT INTO verification_results(invoice_id,status,warnings,created_at) VALUES (?,?,?,?)',
                     (invoice_id, result.status, json.dumps(result.warnings), stamp))
        conn.execute('INSERT INTO processing_history(invoice_id,event,created_at) VALUES (?,?,?)',
                     (invoice_id, event, stamp))
    return invoice_id


def delete_invoice(invoice_id: int, path=None):
    with connection(path) as conn:
        conn.execute('DELETE FROM invoices WHERE id=?', (invoice_id,))
