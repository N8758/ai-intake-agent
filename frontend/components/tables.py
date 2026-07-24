import pandas as pd
import streamlit as st


def render_table(
    data,
    title: str = "",
    height: int = 500,
):
    """
    Display a dataframe with a title.
    """

    if title:
        st.subheader(title)

    if data is None:
        st.info("No data available.")
        return

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No records found.")
        return

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=height,
    )


def searchable_table(
    data,
    search_column: str,
    title: str = "",
):
    """
    Display a searchable dataframe.
    """

    if title:
        st.subheader(title)

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return df

    search = st.text_input(
        f"🔍 Search {search_column}"
    )

    if search and search_column in df.columns:
        df = df[
            df[search_column]
            .astype(str)
            .str.contains(
                search,
                case=False,
                na=False,
            )
        ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
    )

    return df


def metrics_table(data):
    """
    Display quick metrics.
    """

    df = pd.DataFrame(data)

    if df.empty:
        return

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "Total Records",
            len(df),
        )

    with c2:
        st.metric(
            "Columns",
            len(df.columns),
        )

    with c3:
        st.metric(
            "Rows",
            len(df),
        )