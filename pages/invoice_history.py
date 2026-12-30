import streamlit as st

from modules.database import delete_invoice, get_invoice, list_invoices
from utils.ui import display_value, go_to, heading


def render():
    heading('Invoice History', 'Search and manage previously processed invoices.')
    records = list_invoices()
    number = st.text_input('Search invoice number')
    vendors = sorted({r['vendor_name'] for r in records if r['vendor_name']})
    vendor = st.selectbox('Vendor', ['All vendors', *vendors])
    status = st.selectbox('Verification status', ['All statuses', 'Passed', 'Needs Review', 'Potential Duplicate'])
    filtered = [r for r in records if number.casefold() in (r['invoice_number'] or '').casefold()
                and (vendor == 'All vendors' or r['vendor_name'] == vendor)
                and (status == 'All statuses' or r['status'] == status)]
    if not filtered:
        st.info('No matching invoices.')
        return
    st.dataframe(filtered, hide_index=True, use_container_width=True)
    labels = {r['id']: f"#{r['id']} · {r['invoice_number'] or 'Not found'}" for r in filtered}
    selected = st.selectbox('Select a record', list(labels), format_func=labels.get)
    if st.button('View details'):
        st.json(get_invoice(selected).model_dump())
    if st.button('Open review'):
        st.session_state['review_id'] = selected
        go_to('Smart Review')
    with st.expander('Delete record'):
        confirmed = st.checkbox(f'Confirm permanent deletion of record #{selected}', key=f'delete_{selected}')
        if st.button('Delete selected record', disabled=not confirmed):
            delete_invoice(selected)
            if st.session_state.get('preview', (None, None, None))[2] == selected:
                st.session_state.pop('preview', None)
                st.session_state.pop('processed_hash', None)
            st.rerun()
