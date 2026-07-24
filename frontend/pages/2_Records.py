import requests
import pandas as pd
import streamlit as st
from datetime import datetime
from utils import API_URL, REQUEST_TIMEOUT
# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Records",
    page_icon="📋",
    layout="wide",
)


st.title("📋 Records")
st.caption("View and manage all processed healthcare records.")

# --------------------------------------------------
# Session State
# --------------------------------------------------

if "records" not in st.session_state:
    st.session_state.records = []

if "selected_record" not in st.session_state:
    st.session_state.selected_record = None

# --------------------------------------------------
# API Helpers
# --------------------------------------------------

@st.cache_data(ttl=30)
def get_records():
    try:
        response = requests.get(
            f"{API_URL}/records",
            timeout=REQUEST_TIMEOUT,
        )

        if response.status_code == 200:
            data = response.json()

            if isinstance(data, list):
                return data

            return []

        st.error(response.text)
        return []

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI backend.\n\n"
            "Start the backend first."
        )
        return []

    except Exception as e:
        st.error(str(e))
        return []

        if response.status_code == 200:
            data = response.json()

            if isinstance(data, list):
                return data

            return []

        st.error(response.text)
        return []

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI backend.\n\n"
            "Start the backend first."
        )
        return []

    except Exception as e:
        st.error(str(e))
        return []


def refresh():
    st.cache_data.clear()
    st.session_state.records = get_records()


# --------------------------------------------------
# Load Records
# --------------------------------------------------

if len(st.session_state.records) == 0:
    st.session_state.records = get_records()

records = st.session_state.records

# --------------------------------------------------
# Header
# --------------------------------------------------

col1, col2 = st.columns([8, 2])

with col1:
    st.subheader("All Records")

with col2:

    if st.button(
        "🔄 Refresh",
        use_container_width=True,
    ):
        refresh()
        st.rerun()

# --------------------------------------------------
# Empty State
# --------------------------------------------------

if len(records) == 0:

    st.info("No records available.")

    st.stop()

# --------------------------------------------------
# DataFrame
# --------------------------------------------------

df = pd.DataFrame(records)

# --------------------------------------------------
# Search
# --------------------------------------------------

search = st.text_input(
    "🔍 Search",
    placeholder="Search by name, email, phone, source...",
)

if search:

    keyword = search.lower()

    df = df[
        df.astype(str)
        .apply(
            lambda row: row.str.lower().str.contains(keyword)
        )
        .any(axis=1)
    ]

# --------------------------------------------------
# Filters
# --------------------------------------------------

left, middle, right = st.columns(3)

priority_options = ["All"]

if "priority" in df.columns:

    priority_options.extend(
        sorted(
            df["priority"]
            .dropna()
            .unique()
            .tolist()
        )
    )

classification_options = ["All"]

if "classification" in df.columns:

    classification_options.extend(
        sorted(
            df["classification"]
            .dropna()
            .unique()
            .tolist()
        )
    )

source_options = ["All"]

if "source" in df.columns:

    source_options.extend(
        sorted(
            df["source"]
            .dropna()
            .unique()
            .tolist()
        )
    )

with left:

    priority_filter = st.selectbox(
        "Priority",
        priority_options,
    )

with middle:

    classification_filter = st.selectbox(
        "Classification",
        classification_options,
    )

with right:

    source_filter = st.selectbox(
        "Source",
        source_options,
    )

if priority_filter != "All":

    df = df[
        df["priority"] == priority_filter
    ]

if classification_filter != "All":

    df = df[
        df["classification"] == classification_filter
    ]

if source_filter != "All":

    df = df[
        df["source"] == source_filter
    ]


    # --------------------------------------------------
# Statistics
# --------------------------------------------------

st.divider()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Records",
        len(df)
    )

with col2:

    if "priority" in df.columns:
        st.metric(
            "High Priority",
            len(df[df["priority"] == "HIGH"])
        )

with col3:

    if "classification" in df.columns:
        st.metric(
            "Patients",
            len(
                df[
                    df["classification"]
                    .astype(str)
                    .str.upper()
                    .str.contains("PATIENT")
                ]
            )
        )

    
with col4:

    if "classification" in df.columns:
        st.metric(
            "Leads",
            len(
                df[
                    df["classification"]
                    .astype(str)
                    .str.upper()
                    .str.contains("LEAD")
                ]
            )
        )

st.divider()

# --------------------------------------------------
# Display Table
# --------------------------------------------------

display_df = df.copy()

preferred_columns = [
    "id",
    "full_name",
    "email",
    "phone",
    "source",
    "classification",
    "priority",
    "lead_status",
    "appointment_status",
    "created_at",
]

available_columns = [
    col
    for col in preferred_columns
    if col in display_df.columns
]

if available_columns:

    st.dataframe(
        display_df[available_columns],
        use_container_width=True,
        hide_index=True,
    )

else:

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

st.divider()

# --------------------------------------------------
# Record Selector
# --------------------------------------------------

if "id" in df.columns:

    selected_id = st.selectbox(
        "Select Record",
        df["id"].tolist(),
    )

    selected_record = df[
        df["id"] == selected_id
    ].iloc[0]

else:

    selected_record = df.iloc[0]

st.session_state.selected_record = selected_record

st.divider()

# --------------------------------------------------
# Quick Summary
# --------------------------------------------------

st.subheader("Record Summary")

summary1, summary2 = st.columns(2)

with summary1:

    st.write(
        "**Name:**",
        selected_record.get("full_name", "")
    )

    st.write(
        "**Email:**",
        selected_record.get("email", "")
    )

    st.write(
        "**Phone:**",
        selected_record.get("phone", "")
    )

    st.write(
        "**Gender:**",
        selected_record.get("gender", "")
    )

    st.write(
        "**DOB:**",
        selected_record.get("date_of_birth", "")
    )

with summary2:

    st.write(
        "**Source:**",
        selected_record.get("source", "")
    )

    st.write(
        "**Source ID:**",
        selected_record.get("source_id", "")
    )

    st.write(
        "**Classification:**",
        selected_record.get("classification", "")
    )

    st.write(
        "**Priority:**",
        selected_record.get("priority", "")
    )

    st.write(
        "**Lead Status:**",
        selected_record.get("lead_status", "")
    )

st.divider()


# --------------------------------------------------
# Record Details
# --------------------------------------------------

st.subheader("📄 Record Details")

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "Patient",
        "Address",
        "Medical",
        "Metadata",
    ]
)

with tab1:

    c1, c2 = st.columns(2)

    with c1:

        st.text_input(
            "First Name",
            value=str(
                selected_record.get(
                    "first_name",
                    "",
                )
            ),
            disabled=True,
        )

        st.text_input(
            "Last Name",
            value=str(
                selected_record.get(
                    "last_name",
                    "",
                )
            ),
            disabled=True,
        )

        st.text_input(
            "Full Name",
            value=str(
                selected_record.get(
                    "full_name",
                    "",
                )
            ),
            disabled=True,
        )

    with c2:

        st.text_input(
            "Email",
            value=str(
                selected_record.get(
                    "email",
                    "",
                )
            ),
            disabled=True,
        )

        st.text_input(
            "Phone",
            value=str(
                selected_record.get(
                    "phone",
                    "",
                )
            ),
            disabled=True,
        )

        st.text_input(
            "Gender",
            value=str(
                selected_record.get(
                    "gender",
                    "",
                )
            ),
            disabled=True,
        )

with tab2:

    st.text_area(
        "Address",
        value=str(
            selected_record.get(
                "address",
                "",
            )
        ),
        disabled=True,
        height=80,
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        st.text_input(
            "City",
            value=str(
                selected_record.get(
                    "city",
                    "",
                )
            ),
            disabled=True,
        )

    with c2:

        st.text_input(
            "State",
            value=str(
                selected_record.get(
                    "state",
                    "",
                )
            ),
            disabled=True,
        )

    with c3:

        st.text_input(
            "Country",
            value=str(
                selected_record.get(
                    "country",
                    "",
                )
            ),
            disabled=True,
        )

with tab3:

    st.text_input(
        "Condition",
        value=str(
            selected_record.get(
                "condition",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Appointment Date",
        value=str(
            selected_record.get(
                "appointment_date",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Appointment Status",
        value=str(
            selected_record.get(
                "appointment_status",
                "",
            )
        ),
        disabled=True,
    )

with tab4:

    st.text_input(
        "Source",
        value=str(
            selected_record.get(
                "source",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Source ID",
        value=str(
            selected_record.get(
                "source_id",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Priority",
        value=str(
            selected_record.get(
                "priority",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Classification",
        value=str(
            selected_record.get(
                "classification",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Lead Status",
        value=str(
            selected_record.get(
                "lead_status",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Created At",
        value=str(
            selected_record.get(
                "created_at",
                "",
            )
        ),
        disabled=True,
    )

    st.text_input(
        "Updated At",
        value=str(
            selected_record.get(
                "updated_at",
                "",
            )
        ),
        disabled=True,
    )

# --------------------------------------------------
# JSON Preview
# --------------------------------------------------

st.divider()

st.subheader("📝 Raw JSON")

st.json(selected_record.to_dict())

# --------------------------------------------------
# Download
# --------------------------------------------------

st.download_button(
    label="⬇ Download Record JSON",
    data=selected_record.to_json(indent=4),
    file_name=f"record_{selected_record.get('id')}.json",
    mime="application/json",
)

# --------------------------------------------------
# Footer
# --------------------------------------------------

st.divider()

st.success("Record loaded successfully.")