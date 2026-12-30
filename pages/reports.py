import pandas as pd
import plotly.express as px
import streamlit as st

from modules.database import list_invoices
from utils.ui import heading


def render():
    heading('Reports', 'Processing summaries and downloadable records.')
    records = list_invoices()
    cols = st.columns(3)
    cols[0].metric('Processed', len(records), border=True)
    cols[1].metric('Verified', sum(r['status'] == 'Passed' for r in records), border=True)
    cols[2].metric('Duplicates', sum(r['status'] == 'Potential Duplicate' for r in records), border=True)
    if not records:
        st.info('Reports will appear after invoices are processed.')
        return
    frame = pd.DataFrame(records)
    frame['Month'] = frame.created_at.str[:7]
    monthly = frame.groupby(['Month', 'status']).size().reset_index(name='Count')
    st.plotly_chart(px.bar(monthly, x='Month', y='Count', color='status', title='Monthly processing'),
                    use_container_width=True)
    st.caption(f"Unverified invoices: {sum(r['status'] != 'Passed' for r in records)}")
    st.download_button('Download CSV report', frame.to_csv(index=False).encode('utf-8-sig'),
                       file_name='invoice-report.csv', mime='text/csv')
