import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
DB_PATH = Path(os.getenv('INVOICE_DB_PATH') or ROOT / 'data' / 'invoices.sqlite3')
API_KEY = os.getenv('GEMINI_API_KEY', '').strip()
MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
_windows_tesseract = Path(r'C:\Program Files\Tesseract-OCR\tesseract.exe')
TESSERACT_CMD = os.getenv('TESSERACT_CMD', '').strip() or (
    str(_windows_tesseract) if os.name == 'nt' and _windows_tesseract.is_file() else ''
)
MAX_UPLOAD_MB = int(os.getenv('MAX_UPLOAD_MB', '20'))
MAX_PDF_PAGES = int(os.getenv('MAX_PDF_PAGES', '30'))
