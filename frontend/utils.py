import os

import requests
import streamlit as st

from dotenv import load_dotenv
# =====================================================
# Backend Configuration
# =====================================================

API_URL = os.getenv("BACKEND_URL", "https://ai-intake-agent.onrender.com")

REQUEST_TIMEOUT = int(
    os.getenv("REQUEST_TIMEOUT", "300")
)


# =====================================================
# API Helper
# =====================================================

def api_get(endpoint: str):
    """
    Send GET request to backend.
    """

    try:

        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "❌ Unable to connect to FastAPI backend."
        )

    except requests.exceptions.Timeout:

        st.error(
            "❌ Request timed out."
        )

    except requests.exceptions.HTTPError as e:

        st.error(
            f"HTTP Error: {e}"
        )

    except Exception as e:

        st.error(str(e))

    return []


def api_post(endpoint: str, data=None):
    """
    Send POST request to backend.
    """

    try:

        response = requests.post(
            f"{API_URL}{endpoint}",
            json=data,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "❌ Unable to connect to FastAPI backend."
        )

    except requests.exceptions.Timeout:

        st.error(
            "❌ Request timed out."
        )

    except requests.exceptions.HTTPError as e:

        st.error(
            f"HTTP Error: {e}"
        )

    except Exception as e:

        st.error(str(e))

    return None


# =====================================================
# Refresh
# =====================================================

def refresh_data():
    """
    Clear Streamlit cache and rerun.
    """

    st.cache_data.clear()
    st.rerun()


# =====================================================
# Data Helpers
# =====================================================

def safe_value(value, default="-"):
    """
    Return default value if None.
    """

    if value is None:
        return default

    return value


def status_color(status):
    """
    Return emoji for status.
    """

    if not status:
        return "⚪"

    status = str(status).upper()

    if status in [
        "SUCCESS",
        "COMPLETED",
        "DONE",
    ]:
        return "🟢"

    if status in [
        "FAILED",
        "ERROR",
    ]:
        return "🔴"

    if status in [
        "PENDING",
        "WAITING",
    ]:
        return "🟡"

    if status in [
        "RUNNING",
        "PROCESSING",
    ]:
        return "🔵"

    return "⚪"


def format_datetime(value):
    """
    Format datetime for display.
    """

    if not value:
        return "-"

    return str(value).replace("T", " ")


# =====================================================
# Page Header
# =====================================================

def page_header(
    title: str,
    subtitle: str = "",
):
    """
    Display a consistent page header.
    """

    st.title(title)

    if subtitle:
        st.caption(subtitle)

    st.divider()
