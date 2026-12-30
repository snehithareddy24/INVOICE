import hashlib

import streamlit as st

from modules.ai_extractor import extract_invoice
from modules.database import list_invoices, save_invoice
from modules.duplicate_detector import find_duplicates
from modules.invoice_validator import verify
from modules.pdf_processor import extract_text
from utils.config import API_KEY, MAX_UPLOAD_MB
from utils.ui import go_to, heading


def render():
    heading('Upload Invoice', 'Extract invoice details from an image or PDF.')
    st.caption(f'JPG, JPEG, PNG or PDF · Up to {MAX_UPLOAD_MB} MB')
    upload = st.file_uploader('Drop an invoice here or browse files', type=['jpg', 'jpeg', 'png', 'pdf'])
    if upload is None:
        return
    data = upload.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    if st.session_state.get('upload_hash') != digest:
        st.session_state['upload_hash'] = digest
        st.session_state.pop('ocr_result', None)
        st.session_state.pop('processed_hash', None)
        st.session_state.pop('ai_attempt_hash', None)
    st.info('Processing sends extracted document text to the configured Gemini service.')
    if not API_KEY:
        st.warning('Set GEMINI_API_KEY in .env and restart the app to enable AI extraction.')
    if st.button('Read invoice', type='primary') or 'ocr_result' not in st.session_state:
        try:
            with st.spinner('Reading document text…'):
                st.session_state['ocr_result'] = extract_text(upload.name, data)
        except Exception as exc:
            st.error(str(exc) if isinstance(exc, ValueError) else 'Document reading failed. Try another file.')
            return
    result = st.session_state.get('ocr_result')
    if not result:
        return
    text, diagnostics = result
    st.success('Document text extracted.')
    with st.expander('OCR diagnostics and extracted text'):
        st.dataframe(diagnostics, hide_index=True)
        st.text_area('Extracted text', text, height=220, disabled=True)
    if st.session_state.get('processed_hash') == digest:
        if st.button('Open smart review'):
            go_to('Smart Review')
        return
    consent = st.checkbox('Allow sending extracted text to Gemini automatically', key='ai_consent')
    retry = st.button('Retry structured extraction', disabled=not bool(API_KEY) or not consent)
    if API_KEY and consent and (retry or st.session_state.get('ai_attempt_hash') != digest):
        st.session_state['ai_attempt_hash'] = digest
        try:
            with st.spinner('Structuring invoice details…'):
                invoice = extract_invoice(text)
                if any(d.get('mean_confidence') is not None and d['mean_confidence'] < 60 for d in diagnostics):
                    invoice.low_confidence_fields.append('OCR text quality')
                duplicates = find_duplicates(invoice, list_invoices())
                result = verify(invoice, duplicates)
                invoice_id = save_invoice(invoice, result)
            st.session_state['review_id'] = invoice_id
            st.session_state['preview'] = (upload.name, data, invoice_id)
            st.session_state['processed_hash'] = digest
            go_to('Smart Review')
        except Exception as exc:
            st.error(str(exc) if isinstance(exc, ValueError) else 'Could not save the invoice. Check database access and retry.')
