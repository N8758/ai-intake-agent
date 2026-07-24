import streamlit as st


def metric_card(
    title: str,
    value,
    delta=None,
):
    """
    Display a single metric card.
    """

    st.metric(
        label=title,
        value=value,
        delta=delta,
    )


def four_metric_cards(
    metric1: tuple,
    metric2: tuple,
    metric3: tuple,
    metric4: tuple,
):
    """
    Display four metric cards.
    """

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            metric1[0],
            metric1[1],
        )

    with c2:
        st.metric(
            metric2[0],
            metric2[1],
        )

    with c3:
        st.metric(
            metric3[0],
            metric3[1],
        )

    with c4:
        st.metric(
            metric4[0],
            metric4[1],
        )


def info_card(
    title: str,
    message: str,
):
    """
    Display an informational card.
    """

    st.info(f"**{title}**\n\n{message}")


def success_card(
    title: str,
    message: str,
):
    """
    Display a success card.
    """

    st.success(f"**{title}**\n\n{message}")


def warning_card(
    title: str,
    message: str,
):
    """
    Display a warning card.
    """

    st.warning(f"**{title}**\n\n{message}")


def error_card(
    title: str,
    message: str,
):
    """
    Display an error card.
    """

    st.error(f"**{title}**\n\n{message}")


def statistics_card(
    title: str,
    value,
    description: str = "",
):
    """
    Display a simple statistics card.
    """

    st.container(border=True)

    st.markdown(f"### {title}")
    st.markdown(f"## {value}")

    if description:
        st.caption(description)