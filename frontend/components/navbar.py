import streamlit as st


def render_navbar(title: str, subtitle: str = ""):
    """
    Reusable top navigation/header for all pages.
    """

    col1, col2 = st.columns([8, 2])

    with col1:
        st.title(title)

        if subtitle:
            st.caption(subtitle)

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button(
            "🔄 Refresh",
            use_container_width=True,
        ):
            st.cache_data.clear()
            st.rerun()

    st.divider()