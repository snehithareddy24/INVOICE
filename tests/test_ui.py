from pathlib import Path

from streamlit.testing.v1 import AppTest

from modules import database as db
from modules.invoice_validator import verify

APP = Path(__file__).resolve().parents[1] / 'app.py'


def test_navigation_and_review(tmp_path, monkeypatch, invoice):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'ui.sqlite3')
    db.initialize()
    ident = db.save_invoice(invoice, verify(invoice))
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not app.exception
    for page in ['Upload Invoice', 'Smart Review', 'Invoice History', 'Reports', 'Dashboard']:
        app.radio(key='navigation').set_value(page).run()
        assert not app.exception, page
        assert app.title[0].value == page
    app.radio(key='navigation').set_value('Smart Review').run()
    app.text_input[0].set_value('INV-EDITED')
    next(button for button in app.button if button.label == 'Re-verify and save').click().run()
    assert not app.exception
    assert db.get_invoice(ident).invoice_number == 'INV-EDITED'


def test_history_review_and_report(tmp_path, monkeypatch, invoice, documents):
    monkeypatch.setattr(db, 'DB_PATH', tmp_path / 'review.sqlite3')
    db.initialize()
    ident = db.save_invoice(invoice, verify(invoice))
    app = AppTest.from_file(str(APP), default_timeout=20).run()
    app.radio(key='navigation').set_value('Invoice History').run()
    next(button for button in app.button if button.label == 'Open review').click().run()
    assert not app.exception
    assert app.title[0].value == 'Smart Review'
    # Start a fresh test session for preview rendering after the navigation rerun.
    app = AppTest.from_file(str(APP), default_timeout=20)
    app.session_state['preview'] = ('sample.pdf', documents['pdf'], ident)
    app.session_state['navigation'] = 'Smart Review'
    app.run()
    assert not app.exception
    assert len(app.get('imgs')) > 0
    app.radio(key='navigation').set_value('Reports').run()
    assert not app.exception
    assert len(app.get('download_button')) == 1
