# Invoice Studio

A local-first Streamlit workspace for reading invoices, reviewing extracted fields, and tracking verification results. Built for Python beginners. Image text is read with Tesseract, including scanned PDF pages. Gemini receives the extracted text only when you enable automatic AI structuring on the upload screen.

For a step-by-step VS Code and Gemini setup walkthrough, see [BEGINNER_GUIDE.md](BEGINNER_GUIDE.md).

## Architecture

1. The upload screen validates the file type, signature and size.
2. `pdf_processor.py` reads embedded PDF text page by page. Pages without sufficient text are rendered and passed to OCR. Image uploads go directly to OCR.
3. `image_preprocessor.py` converts images to grayscale, resizes small images, denoises, thresholds and estimates small rotations. `ocr_engine.py` runs Tesseract and reports word counts and mean OCR confidence.
4. `ai_extractor.py` sends text to Gemini and validates its JSON against the Pydantic models in `models.py`. Absent fields remain null.
5. `invoice_validator.py` checks required fields, dates, totals, taxes and line amounts. `duplicate_detector.py` compares normalized invoice numbers and vendor names.
6. `database.py` saves the invoice, line items, verification results and processing events in SQLite. The review screen can edit and re-verify records.
7. Dashboard, history and reports read from SQLite.

## Folder structure

```text
invoice/
  app.py                     Streamlit entry point and navigation
  requirements.txt           Python dependencies
  packages.txt               Linux packages for Streamlit Cloud
  .env.example               Local configuration template
  .streamlit/config.toml     Theme and upload limit
  modules/
    models.py                Structured invoice and verification models
    image_preprocessor.py    Image preparation
    ocr_engine.py            Tesseract integration
    pdf_processor.py         File reading and PDF rendering
    ai_extractor.py          Gemini structured extraction
    invoice_validator.py     Verification rules
    duplicate_detector.py    Duplicate matching
    database.py              SQLite persistence
  pages/
    dashboard.py             Overview and charts
    upload_invoice.py        Upload and extraction
    smart_review.py          Source preview and editable details
    invoice_history.py       Search, view and confirmed deletion
    reports.py               Monthly summaries and CSV export
  utils/
    config.py                Environment configuration
    security.py              Upload format and size checks
    ui.py                    Shared UI helpers
  scripts/create_samples.py  Fictional documents for manual testing
  tests/                     Automated processing, storage and UI tests
  data/                      Local database and generated samples
```

## Windows setup

### 1. Install Python

Install 64-bit Python 3.10 from [python.org](https://www.python.org/downloads/). Enable the Python launcher during installation. Python 3.10 is the version used for the local test run.

Open PowerShell in the project folder. Replace the path if you placed the project elsewhere.

```powershell
Set-Location "C:\Users\Karegam Snehitha\OneDrive\snehitha ppt\ChatGPT\invoice"
py -3.10 --version
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The commands use the virtual environment's Python directly, so activation is optional.

### 2. Install Tesseract

Install the Windows Tesseract distribution from the [UB Mannheim project](https://github.com/UB-Mannheim/tesseract/wiki), including English language data. A standard installation at `C:\Program Files\Tesseract-OCR\tesseract.exe` is detected automatically.

```powershell
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
```

For a different installation location, set `TESSERACT_CMD` in `.env` to the full executable path. Leave it blank if Tesseract is on PATH or installed in the standard location. Restart Streamlit after changing configuration.

### 3. Configure Gemini

Create an API key in [Google AI Studio](https://aistudio.google.com/). Copy the template and edit the local file in Notepad.

```powershell
Copy-Item .env.example .env
notepad .env
```

Set `GEMINI_API_KEY` to your key. The default `GEMINI_MODEL` is `gemini-3.5-flash-lite`. Change it to a supported structured-output model available to your account if necessary. Keep the key private and never commit `.env`. API usage may incur charges. Review Google's data handling terms before sending real invoices.

### 4. Run

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed in the terminal, normally http://localhost:8501. Press Ctrl+C to stop. Without an API key, OCR still works and the upload screen explains how to configure AI extraction.

## Using the application

1. Open **Upload Invoice** and drop a JPG, JPEG, PNG or PDF. Text reading starts automatically.
2. Expand the diagnostics to inspect the extracted text and OCR confidence. Blurry images may require a clearer scan.
3. Enable **Allow sending extracted text to Gemini automatically**. The structured result is validated, verified and saved, then the review opens.
4. Compare the original with editable fields. Correct values, review flagged fields and select **Re-verify and save**. A record with unresolved warnings remains unverified.
5. Use **Invoice History** to search, filter, open or permanently delete a record after confirmation. **Reports** exports the current records as CSV.

Missing values are stored as null and shown as “Not found” in review inputs. Verification uses a 0.02 amount tolerance. GSTIN is checked for format and flagged when absent, including for non-GST invoices where a reviewer must consider applicability. Duplicate matching requires both vendor and invoice number. This is a review aid and does not establish authenticity or authorize payment.

## Test documents

Generate fictional files without using any real customer information.

```powershell
.\.venv\Scripts\python.exe scripts\create_samples.py
```

Files appear in `data/sample_documents/`. Upload `invoice.jpg`, `invoice.jpeg`, `invoice.png`, `text.pdf` and `scanned.pdf` separately. They share an invoice number and vendor, so later uploads should be flagged as potential duplicates. Try `poor.png` to see how low-quality OCR behaves. In Smart Review, change the total and re-verify to see a calculation warning.

## Automated tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests generate fictional documents in memory. Image and scanned-PDF tests use the actual Tesseract executable and skip when it is unavailable. Other tests cover embedded PDFs, invalid files, missing fields, incorrect totals, duplicates, database lifecycle and Streamlit navigation and editing. AI responses are mocked in tests, so no API key or network is required. A live Gemini request is a separate manual check.

## File handling

Uploaded bytes and extracted text are kept in the current Streamlit session for preview and diagnostics. Original files are not written to disk by the application. The database stores extracted invoice fields and verification history in `data/invoices.sqlite3`. The source preview is unavailable after the session ends; history still contains the extracted record. Database files contain potentially sensitive business information. Restrict access to the machine and back up or remove records according to your retention needs.

The default limit is 20 MB and 30 PDF pages. `MAX_UPLOAD_MB` and `MAX_PDF_PAGES` can be set in `.env`. If increasing the upload limit, also update `server.maxUploadSize` in `.streamlit/config.toml`. Image resolution is limited to reduce excessive memory use.

## GitHub

Create an empty repository on GitHub, then run these commands in the project folder. Replace the URL with your repository URL.

```powershell
git status
git add .
git commit -m "Build invoice processing workspace"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

If an origin already exists, inspect it with `git remote -v` and use the intended existing remote. The ignore file excludes local credentials, the virtual environment, database and generated samples. Inspect `git status` before committing.

## Streamlit Community Cloud

1. Push the project to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app from the repository, select the branch and set the entry point to `app.py`.
3. Select a supported Python version compatible with the requirements, such as Python 3.11.
4. In Advanced settings, add secrets using TOML syntax.

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

5. Deploy and check the build logs. `packages.txt` requests the Linux Tesseract executable and English language data. Windows executables cannot run on Cloud.
6. Test a fictional image and scanned PDF in the deployed app.

See [Cloud dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies) and [Cloud secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

Cloud local files can be lost on restart or redeployment. SQLite is suitable for a single local instance and small demonstrations. For durable multi-user use, provision persistent storage or migrate to a managed database, add authentication and access controls, and review privacy requirements before exposing real invoices. You can set `INVOICE_DB_PATH` to a writable persistent volume path on a host that supports one. The application has no built-in user authentication.

## Troubleshooting

- **Tesseract not found** — install it, check the executable path and restart the app.
- **No text detected** — use a sharper image, higher-resolution scan or unlocked PDF.
- **Gemini unavailable** — check the key, model availability, quota and network access. Retry from the upload screen.
- **Invalid AI response** — retry. Responses are validated before saving.
- **Database error** — check that the data folder or configured database path is writable.
- **PDF preview missing** — original files are session-only. Re-upload to preview a source again.
