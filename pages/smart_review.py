from io import BytesIO

import fitz
import pandas as pd
import streamlit as st

from modules.database import get_invoice, list_invoices, save_invoice
from modules.duplicate_detector import find_duplicates
from modules.invoice_validator import verify
from modules.models import Invoice, LineItem
from utils.ui import display_value, heading, status_badge

TEXT_FIELDS = ('invoice_number', 'invoice_date', 'due_date', 'vendor_name', 'vendor_address',
               'customer_name', 'customer_address', 'gstin', 'currency', 'payment_status')
NUMBER_FIELDS = ('subtotal', 'cgst', 'sgst', 'igst', 'other_taxes', 'discount', 'total')


def preview_file(invoice_id):
    preview = st.session_state.get('preview')
    if not preview or preview[2] != invoice_id:
        st.info('Original file is available only in the upload session. Files are not stored in the database.')
        return
    name, data, _ = preview
    if name.lower().endswith('.pdf'):
        with fitz.open(stream=data, filetype='pdf') as doc:
            page = st.selectbox('PDF page', list(range(1, len(doc) + 1)), key=f'page_{invoice_id}')
            pix = doc[int(page) - 1].get_pixmap(matrix=fitz.Matrix(1.3, 1.3))
            st.image(pix.tobytes('png'), use_container_width=True)
    else:
        st.image(BytesIO(data), use_container_width=True)


def render():
    heading('Smart Review', 'Compare the source document with extracted details and re-verify corrections.')
    records = list_invoices()
    if not records:
        st.info('Upload an invoice before opening a review.')
        return
    ids = [r['id'] for r in records]
    selected = st.session_state.get('review_id')
    index = ids.index(selected) if selected in ids else 0
    labels = {r['id']: f"#{r['id']} · {r['invoice_number'] or 'Not found'} · {r['vendor_name'] or 'Not found'}" for r in records}
    invoice_id = st.selectbox('Invoice', ids, index=index, format_func=labels.get, key='review_selector')
    invoice = get_invoice(invoice_id)
    result = verify(invoice, find_duplicates(invoice, records, invoice_id))
    left, right = st.columns([1, 1.15])
    with left:
        st.subheader('Original document')
        preview_file(invoice_id)
    with right:
        st.subheader('Extracted details')
        status_badge(result.status)
        for warning in result.warnings:
            st.warning(warning)
        with st.expander('Structured JSON'):
            st.json(invoice.model_dump())
            st.download_button('Download invoice JSON', invoice.model_dump_json(indent=2),
                               file_name=f'invoice-{invoice_id}.json', mime='application/json')
        with st.form(f'edit_{invoice_id}'):
            values = {}
            for field in TEXT_FIELDS:
                values[field] = st.text_input(field.replace('_', ' ').title(),
                                             value=getattr(invoice, field) or '',
                                             placeholder='Not found') or None
            for field in NUMBER_FIELDS:
                values[field] = st.number_input(field.replace('_', ' ').title(),
                                                value=getattr(invoice, field), step=0.01, format='%.2f')
            st.caption('Blank fields represent Not found.')
            items = st.data_editor(pd.DataFrame([x.model_dump() for x in invoice.line_items],
                         columns=list(LineItem.model_fields)), num_rows='dynamic', use_container_width=True)
            clear = st.checkbox('I have reviewed the flagged low-confidence fields')
            submitted = st.form_submit_button('Re-verify and save', type='primary')
        if submitted:
            try:
                values['line_items'] = [LineItem.model_validate(row.where(pd.notna(row), None).to_dict())
                                        for _, row in items.astype(object).iterrows()]
                values['low_confidence_fields'] = [] if clear else invoice.low_confidence_fields
                updated = Invoice.model_validate(values)
                checked = verify(updated, find_duplicates(updated, list_invoices(), invoice_id))
                save_invoice(updated, checked, invoice_id)
                st.session_state['review_id'] = invoice_id
                st.rerun()
            except Exception as exc:
                st.error(f'Could not save changes. Check the field values and try again. {type(exc).__name__}')
