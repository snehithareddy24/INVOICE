import sqlite3
import os

import streamlit as st

# Streamlit Cloud exposes top-level secrets as environment variables.
try:
    for setting in ('GEMINI_API_KEY', 'GEMINI_MODEL', 'TESSERACT_CMD', 'MAX_UPLOAD_MB', 'MAX_PDF_PAGES', 'INVOICE_DB_PATH'):
        if setting in st.secrets:
            os.environ.setdefault(setting, str(st.secrets[setting]))
except FileNotFoundError:
    pass

from modules.database import initialize
from pages import dashboard, invoice_history, reports, smart_review, upload_invoice

st.set_page_config(page_title='Invoice Studio', page_icon='📑', layout='wide',
                   initial_sidebar_state='expanded')
st.markdown("""
<style>
    .block-container {max-width: 1450px; padding-top: 2rem; padding-bottom: 3rem;}
    [data-testid="stMetric"] {background: #f7f9fd; border: 1px solid #e1e7f0;
        border-radius: 14px; padding: 16px; box-shadow: 0 2px 8px #1726420a;
        transition: box-shadow .18s ease, border-color .18s ease, transform .18s ease;}
    [data-testid="stMetric"]:hover {border-color: #92aee9;
        box-shadow: 0 5px 16px #2858c51c; transform: translateY(-2px);}
    [data-testid="stSidebar"] {background: #f3f6fb;}
    .brand {color:#172642; font-size:1.45rem; font-weight:700; letter-spacing:-.04em;}
    .brand-sub {color:#53647e; font-size:.8rem; margin-bottom:1.5rem;}
    .overview-banner {background:linear-gradient(110deg,#edf3ff,#f8fbff);
        border:1px solid #dce6fa; border-radius:18px; padding:22px 26px; margin:14px 0 22px;}
    .overview-eyebrow {color:#2858c5; font-size:.73rem; font-weight:700;
        letter-spacing:.12em; text-transform:uppercase;}
    .overview-title {color:#172642; font-size:1.35rem; font-weight:650; margin:5px 0;}
    .overview-copy {color:#53647e; font-size:.92rem;}
    .stButton button, .stDownloadButton button {border-radius: 9px;
        transition: background-color .18s ease, box-shadow .18s ease;}
    .stButton button:hover, .stDownloadButton button:hover {
        border-color: #2858c5; box-shadow: 0 3px 10px #2858c526;}
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 9px; padding: 7px 10px; transition: background-color .18s ease;}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {background: #e2eafb;}
    @media (prefers-reduced-motion: reduce) {
        [data-testid="stMetric"], .stButton button, .stDownloadButton button,
        [data-testid="stSidebar"] label {transition: none !important; transform: none !important;}
    }
</style>
""", unsafe_allow_html=True)

try:
    initialize()
except (sqlite3.Error, OSError):
    st.error('The invoice database could not be opened. Check access to the data folder.')
    st.stop()

screens = {'Dashboard': dashboard.render, 'Upload Invoice': upload_invoice.render,
           'Smart Review': smart_review.render, 'Invoice History': invoice_history.render,
           'Reports': reports.render}
if 'pending_navigation' in st.session_state:
    st.session_state['navigation'] = st.session_state.pop('pending_navigation')
with st.sidebar:
    st.markdown('<div class="brand">Invoice Studio</div><div class="brand-sub">Finance workspace</div>',
                unsafe_allow_html=True)
    page = st.radio('Workspace', list(screens), key='navigation')
try:
    screens[page]()
except sqlite3.Error:
    st.error('A database operation failed. Check that the data folder is available and retry.')
