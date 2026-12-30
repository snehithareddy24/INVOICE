import pandas as pd
import plotly.express as px
import streamlit as st

from modules.database import list_invoices
from utils.ui import go_to, heading


def render():
    heading('Dashboard', 'Your invoice processing overview')
    st.markdown("""
    <div class="overview-banner">
      <div class="overview-eyebrow">Finance workspace</div>
      <div class="overview-title">Invoice intelligence overview</div>
      <div class="overview-copy">Track processing activity and focus on invoices that need review.</div>
    </div>
    """, unsafe_allow_html=True)
    records = list_invoices()
    frame = pd.DataFrame(records)
    counts = [len(records), sum(r['status'] == 'Passed' for r in records),
              sum(r['status'] == 'Needs Review' for r in records),
              sum(r['status'] == 'Potential Duplicate' for r in records)]
    for col, label, value in zip(st.columns(4), ['Processed', 'Verified', 'Needs review', 'Duplicates'], counts):
        col.metric(label, value, border=True)
    if frame.empty:
        st.info('No invoices yet. Upload an invoice to start your dashboard.')
        if st.button('Upload invoice', type='primary'):
            go_to('Upload Invoice')
        return
    totals = frame.dropna(subset=['total', 'currency']).groupby('currency')['total'].sum()
    st.caption('Total invoice amounts by currency')
    for col, (currency, total) in zip(st.columns(min(max(len(totals), 1), 4)), totals.items()):
        col.metric(currency, f'{total:,.2f}', border=True)
    left, right = st.columns(2)
    with left:
        status = frame['status'].value_counts().rename_axis('Status').reset_index(name='Count')
        st.plotly_chart(px.pie(status, names='Status', values='Count', hole=.65,
                              title='Verification outcomes'), use_container_width=True)
    with right:
        monthly = frame.assign(Month=frame.created_at.str[:7]).groupby('Month').size().reset_index(name='Count')
        st.plotly_chart(px.bar(monthly, x='Month', y='Count', title='Processing activity'),
                        use_container_width=True)
    st.subheader('Recent activity')
    st.dataframe(frame.head(10).drop(columns=['id']), use_container_width=True, hide_index=True)
