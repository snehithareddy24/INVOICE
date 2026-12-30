# Build and run Invoice Studio

This guide starts with the project folder, then walks through API setup, the Python modules and the Streamlit interface. The ZIP contains the complete source code for every file. You can run it immediately after installing the prerequisites.

## 1. Extract and open the project

1. Extract `Invoice-Studio.zip` using **Extract All** in Windows.
2. Open VS Code and select **File → Open Folder**.
3. Choose the extracted `Invoice-Studio` folder containing `app.py`.
4. Select **Terminal → New Terminal**. The terminal should be inside the project folder.

The source is organized as follows.

```text
Invoice-Studio/
  app.py
  requirements.txt
  packages.txt
  .env.example
  .streamlit/config.toml
  modules/
    models.py
    image_preprocessor.py
    ocr_engine.py
    pdf_processor.py
    ai_extractor.py
    invoice_validator.py
    duplicate_detector.py
    database.py
  pages/
    dashboard.py
    upload_invoice.py
    smart_review.py
    invoice_history.py
    reports.py
  utils/
    config.py
    security.py
    ui.py
  tests/
  scripts/
  data/
```

If creating the project manually, create these folders in VS Code using the Explorer's **New Folder** button. Copy the corresponding complete files from the ZIP. The `__init__.py` files inside Python packages are included in the archive.

## 2. Install Python and dependencies

Install 64-bit Python 3.10 from [python.org](https://www.python.org/downloads/) and enable the Python launcher. In the VS Code PowerShell terminal, run each command in order.

```powershell
py -3.10 --version
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The virtual environment contains the packages for this project. In VS Code, press **Ctrl+Shift+P**, choose **Python: Select Interpreter**, and select `.venv\Scripts\python.exe`. Install the Microsoft Python extension if that command is unavailable.

## 3. Install OCR

Install Tesseract for Windows from the [UB Mannheim project](https://github.com/UB-Mannheim/tesseract/wiki), including English language data.

```powershell
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
```

The app detects the standard Windows installation. If yours is elsewhere, put the executable path in `TESSERACT_CMD` in your local `.env` file.

## 4. Create a Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/).
2. Sign in and create an API key for your project.
3. In VS Code's terminal, create the local configuration file.

```powershell
Copy-Item .env.example .env
notepad .env
```

Set the values in Notepad and save. Replace the example value with your own key.

```dotenv
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-3.5-flash-lite
TESSERACT_CMD=
MAX_UPLOAD_MB=20
MAX_PDF_PAGES=30
```

Keep the key private. The app sends extracted invoice text to Gemini after you enable AI processing on the upload screen. API usage may cost money. Model access depends on your account. If needed, choose an available structured-output model in `GEMINI_MODEL` and restart the app.

## 5. Understand the code in order

Open each file in VS Code to see its full implementation. The snippets below show where the pieces connect.

### A. Configuration and data

`utils/config.py` loads local settings. `modules/models.py` defines the structured data and validates types using Pydantic.

```python
from pydantic import BaseModel

class ExampleField(BaseModel):
    invoice_number: str | None = None
```

The actual `Invoice` model also includes dates, addresses, taxes, totals and line items. A missing value is represented by `None`.

### B. Read the document

`modules/pdf_processor.py` handles images and PDFs. It uses embedded PDF text when available and OCR for scanned pages. `modules/image_preprocessor.py` prepares images with OpenCV. `modules/ocr_engine.py` calls Tesseract.

```python
from modules.pdf_processor import extract_text
from pathlib import Path

path = Path("data/sample_documents/invoice.png")
text, diagnostics = extract_text(path.name, path.read_bytes())
print(text)
print(diagnostics)
```

Generate sample documents first using the command in step 7. This example is for a local fictional invoice.

### C. Structure the text with AI

`modules/ai_extractor.py` requests a JSON response matching the invoice model and validates the response. The application handles missing keys and failed requests.

```python
from modules.ai_extractor import extract_invoice

# text comes from extract_text above
invoice = extract_invoice(text)
print(invoice.model_dump_json(indent=2))
```

This call uses your configured key and sends text to the API.

### D. Verify and save

`modules/invoice_validator.py` checks dates, required fields and amounts. `modules/duplicate_detector.py` matches invoice number and vendor. `modules/database.py` stores results in SQLite.

```python
from modules.database import initialize, list_invoices, save_invoice
from modules.duplicate_detector import find_duplicates
from modules.invoice_validator import verify

initialize()
duplicates = find_duplicates(invoice, list_invoices())
result = verify(invoice, duplicates)
record_id = save_invoice(invoice, result)
```

The verification result contains a status and warning messages. Review records before using them for business decisions.

### E. Build the interface

`app.py` configures Streamlit and routes the sidebar to the five screen modules. Each screen exposes a `render()` function. `pages/upload_invoice.py` connects file upload to extraction. `pages/smart_review.py` displays the source beside editable fields. History and reports read from SQLite.

The dashboard uses metric cards and Plotly charts. The theme lives in `.streamlit/config.toml`. The CSS in `app.py` adds subtle card, button and sidebar hover effects and respects reduced-motion preferences.

## 6. Start Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the URL printed in the terminal, usually http://localhost:8501. Stop the server with **Ctrl+C**. Restart after editing `.env`.

## 7. Try an invoice

Generate fictional sample files.

```powershell
.\.venv\Scripts\python.exe scripts\create_samples.py
```

1. Open **Upload Invoice**.
2. Choose `data/sample_documents/invoice.png` or `scanned.pdf`.
3. Expand the OCR diagnostics to see the recognized text.
4. Enable **Allow sending extracted text to Gemini automatically**.
5. In **Smart Review**, edit the total and select **Re-verify and save** to see the warning.
6. Open **Invoice History** to find the saved record. Upload the same invoice again to check duplicate detection.
7. Open **Reports** and download the CSV. In Smart Review, expand **Structured JSON** to download the invoice JSON.

## 8. Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The OCR tests require Tesseract and skip if it is unavailable. AI tests use simulated responses and do not contact Gemini. A live API test requires your key.

## 9. Troubleshooting

- **Python not recognized** — install Python with the launcher and reopen VS Code.
- **Module not found** — install requirements into `.venv` and select that interpreter.
- **Tesseract not found** — check the executable path and restart Streamlit.
- **No text detected** — use a clearer scan or an unlocked PDF.
- **AI extraction fails** — check the key, model access, quota and connection.
- **Port already in use** — run with `--server.port 8502` and open the new URL.

## 10. Publish or share

See the GitHub and Streamlit Community Cloud sections in `README.md`. The archive excludes local credentials, the virtual environment and the database. Each person must install dependencies and configure their own key. Original uploaded documents are session-only. The app has no built-in sign-in, so keep real invoices in a private environment.
