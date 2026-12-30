import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
_db_path = Path(os.getenv('INVOICE_DB_PATH') or 'data/invoices.sqlite3')
DB_PATH = _db_path if _db_path.is_absolute() else ROOT / _db_path
API_KEY = os.getenv('GEMINI_API_KEY', '').strip()
MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
_windows_tesseract = Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe')
_tesseract_setting = os.getenv('TESSERACT_CMD', 'auto').strip()
TESSERACT_CMD = ('' if _tesseract_setting.lower() == 'auto' else _tesseract_setting) or (
    str(_windows_tesseract) if os.name == 'nt' and _windows_tesseract.is_file() else ''
)
MAX_UPLOAD_MB = int(os.getenv('MAX_UPLOAD_MB', '20'))
MAX_PDF_PAGES = int(os.getenv('MAX_PDF_PAGES', '30'))
