import streamlit as st


def heading(title: str, subtitle: str):
    st.title(title)
    st.caption(subtitle)


def status_badge(status: str):
    if status == 'Passed':
        st.success(status)
    elif status == 'Potential Duplicate':
        st.error(status)
    else:
        st.warning(status)


def display_value(value):
    return 'Not found' if value is None or value == '' else str(value)


def go_to(page: str):
    if page == 'Smart Review':
        st.session_state.pop('review_selector', None)
    st.session_state['pending_navigation'] = page
    st.rerun()
