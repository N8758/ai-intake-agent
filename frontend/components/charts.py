import pandas as pd
import streamlit as st


def bar_chart(
    data,
    x_column: str,
    y_column: str,
    title: str = "",
):
    """
    Display a bar chart.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if title:
        st.subheader(title)

    st.bar_chart(
        data=df,
        x=x_column,
        y=y_column,
        use_container_width=True,
    )


def line_chart(
    data,
    x_column: str,
    y_column: str,
    title: str = "",
):
    """
    Display a line chart.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if title:
        st.subheader(title)

    st.line_chart(
        data=df,
        x=x_column,
        y=y_column,
        use_container_width=True,
    )


def area_chart(
    data,
    x_column: str,
    y_column: str,
    title: str = "",
):
    """
    Display an area chart.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if title:
        st.subheader(title)

    st.area_chart(
        data=df,
        x=x_column,
        y=y_column,
        use_container_width=True,
    )


def pie_chart(
    data,
    column: str,
    title: str = "",
):
    """
    Display a pie chart using value counts.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if column not in df.columns:
        st.warning(f"{column} not found.")
        return

    if title:
        st.subheader(title)

    counts = df[column].value_counts()

    st.pyplot(
        counts.plot.pie(
            autopct="%1.1f%%",
            ylabel="",
            figsize=(5, 5),
        ).figure
    )


def value_counts_chart(
    data,
    column: str,
    title: str = "",
):
    """
    Display a value count bar chart.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if column not in df.columns:
        st.warning(f"{column} not found.")
        return

    if title:
        st.subheader(title)

    counts = (
        df[column]
        .value_counts()
        .reset_index()
    )

    counts.columns = [column, "Count"]

    st.bar_chart(
        counts,
        x=column,
        y="Count",
        use_container_width=True,
    )


def histogram(
    data,
    column: str,
    bins: int = 10,
    title: str = "",
):
    """
    Display a histogram.
    """

    df = pd.DataFrame(data)

    if df.empty:
        st.info("No data available.")
        return

    if column not in df.columns:
        st.warning(f"{column} not found.")
        return

    if title:
        st.subheader(title)

    st.write(
        df[column].value_counts(
            bins=bins
        ).sort_index()
    )