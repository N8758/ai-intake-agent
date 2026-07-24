import requests
import pandas as pd
import streamlit as st

from utils import API_URL, REQUEST_TIMEOUT

# =====================================================
# Page Configuration
# =====================================================

st.set_page_config(
    page_title="Generated Messages",
    page_icon="💬",
    layout="wide",
)


st.title("💬 AI Generated Messages")
st.caption("View AI-generated email, SMS, and WhatsApp messages")

st.divider()

# =====================================================
# Session State
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_message" not in st.session_state:
    st.session_state.selected_message = None

# =====================================================
# API
# =====================================================

@st.cache_data(ttl=30)
def load_messages():

    try:

        response = requests.get(
    f"{API_URL}/messages",
    timeout=REQUEST_TIMEOUT,
)

        if response.status_code == 200:
            return response.json()

        st.error(response.text)
        return []

    except Exception as e:

        st.error(
            f"Unable to connect to backend.\n\n{e}"
        )

        return []


def refresh():

    st.cache_data.clear()

    st.session_state.messages = load_messages()


# =====================================================
# Load Data
# =====================================================

if len(st.session_state.messages) == 0:

    st.session_state.messages = load_messages()

messages = st.session_state.messages

# =====================================================
# Header
# =====================================================

left, right = st.columns([8,2])

with left:

    st.subheader("Generated Messages")

with right:

    if st.button(
        "🔄 Refresh",
        use_container_width=True,
    ):

        refresh()

        st.rerun()

# =====================================================
# Empty State
# =====================================================

if len(messages) == 0:

    st.info("No generated messages found.")

    st.stop()

# =====================================================
# DataFrame
# =====================================================

df = pd.DataFrame(messages)

# =====================================================
# Dashboard Metrics
# =====================================================

st.divider()

m1, m2, m3, m4 = st.columns(4)

with m1:

    st.metric(
        "Total Messages",
        len(df),
    )

with m2:

    if "channel" in df.columns:

        st.metric(
            "Channels",
            df["channel"].nunique(),
        )

with m3:

    if "status" in df.columns:

        st.metric(
            "Status Types",
            df["status"].nunique(),
        )

with m4:

    if "record_id" in df.columns:

        st.metric(
            "Linked Records",
            df["record_id"].nunique(),
        )

st.divider()


# =====================================================
# Search & Filters
# =====================================================

st.subheader("🔍 Search & Filters")

search_col, channel_col, status_col = st.columns(3)

with search_col:

    search_text = st.text_input(
        "Search",
        placeholder="Search subject or message...",
    )

channel_options = ["All"]

if "channel" in df.columns:

    channel_options.extend(
        sorted(
            df["channel"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )
    )

with channel_col:

    channel_filter = st.selectbox(
        "Channel",
        channel_options,
    )

status_options = ["All"]

if "status" in df.columns:

    status_options.extend(
        sorted(
            df["status"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )
    )

with status_col:

    status_filter = st.selectbox(
        "Status",
        status_options,
    )

# =====================================================
# Apply Filters
# =====================================================

filtered_df = df.copy()

if search_text:

    keyword = search_text.lower()

    filtered_df = filtered_df[
        filtered_df.astype(str)
        .apply(
            lambda row: row.str.lower().str.contains(keyword)
        )
        .any(axis=1)
    ]

if channel_filter != "All":

    filtered_df = filtered_df[
        filtered_df["channel"] == channel_filter
    ]

if status_filter != "All":

    filtered_df = filtered_df[
        filtered_df["status"] == status_filter
    ]

# =====================================================
# Messages Table
# =====================================================

st.divider()

st.subheader("📋 Generated Messages")

display_columns = [
    "record_id",
    "channel",
    "subject",
    "status",
    "created_at",
]

available_columns = [
    col
    for col in display_columns
    if col in filtered_df.columns
]

if available_columns:

    st.dataframe(
        filtered_df[available_columns],
        use_container_width=True,
        hide_index=True,
    )

else:

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
    )

# =====================================================
# Select Message
# =====================================================

if filtered_df.empty:

    st.info("No messages match the selected filters.")
    st.stop()

selected_record_id = st.selectbox(
    "Select Record ID",
    filtered_df["record_id"].tolist(),
)

selected_message = (
    filtered_df[
        filtered_df["record_id"] == selected_record_id
    ]
    .iloc[0]
)

st.session_state.selected_message = selected_message

st.divider()


# =====================================================
# Message Details
# =====================================================

st.subheader("💬 Message Details")

message = st.session_state.selected_message

left, right = st.columns(2)

with left:

    st.text_input(
        "Record ID",
        value=str(message.get("record_id", "")),
        disabled=True,
    )

    st.text_input(
        "Channel",
        value=str(message.get("channel", "")),
        disabled=True,
    )

    st.text_input(
        "Status",
        value=str(message.get("status", "")),
        disabled=True,
    )

with right:

    st.text_input(
        "Created At",
        value=str(message.get("created_at", "")),
        disabled=True,
    )

    st.text_input(
        "Message ID",
        value=str(message.get("id", "")),
        disabled=True,
    )

st.divider()

# =====================================================
# Subject
# =====================================================

st.subheader("📧 Subject")

st.text_input(
    "Subject",
    value=str(message.get("subject", "")),
    disabled=True,
)

st.divider()

# =====================================================
# Message Body
# =====================================================

st.subheader("📝 Generated Message")

st.text_area(
    "Message",
    value=str(message.get("message", "")),
    height=350,
    disabled=True,
)

st.divider()

# =====================================================
# Copy Friendly View
# =====================================================

st.subheader("📋 Copy Message")

st.code(
    str(message.get("message", "")),
    language="text",
)

st.divider()

# =====================================================
# Raw JSON
# =====================================================

st.subheader("📄 Raw JSON")

st.json(message)

st.divider()

# =====================================================
# Download
# =====================================================

import json

json_data = json.dumps(
    message,
    indent=4,
    default=str,
)

st.download_button(
    label="⬇ Download Message JSON",
    data=json_data,
    file_name=f"generated_message_{message.get('record_id')}.json",
    mime="application/json",
)

st.divider()

# =====================================================
# Status Badge
# =====================================================

status = str(message.get("status", "")).upper()

if status == "SENT":
    st.success("✅ Message Sent")

elif status == "PENDING":
    st.warning("⏳ Message Pending")

elif status == "FAILED":
    st.error("❌ Message Failed")

else:
    st.info(f"ℹ️ Status: {status}")

st.divider()

st.success("Generated message loaded successfully.")