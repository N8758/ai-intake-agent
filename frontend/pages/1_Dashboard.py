import requests
import pandas as pd
import streamlit as st
from utils import API_URL, REQUEST_TIMEOUT
# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Agent Pipeline Dashboard",
    page_icon="🤖",
    layout="wide",
)


st.title("🤖 AI Agent Pipeline Dashboard")
st.markdown("Healthcare Lead & Patient Processing Dashboard")

if "upload_success" in st.session_state:
    st.success(st.session_state["upload_success"])
    del st.session_state["upload_success"]

st.divider()


# -----------------------------
# API Helpers
# -----------------------------
@st.cache_data(ttl=30, show_spinner=False)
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
            if isinstance(data, dict):
                if "records" in data:
                    return data["records"]
            return []
    except Exception:
        return []


@st.cache_data(ttl=3, show_spinner=False)
def get_job_status(job_id):
    try:
        response = requests.get(
            f"{API_URL}/jobs/{job_id}",
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            return response.json()["data"]
    except Exception:
        return None
    return None

    return []


# -----------------------------
# Load Data Lazily
# -----------------------------
records = []
if st.session_state.get("load_records"):
    with st.spinner("Loading recent records..."):
        records = get_records()

if st.button("Load dashboard records", key="load_dashboard_records"):
    st.session_state.load_records = True
    records = get_records()
    st.rerun()

if len(records) == 0:

    records = [
        {
            "patient_name": "John Doe",
            "classification": "PATIENT",
            "priority": "HIGH",
            "ai_decision": "APPROVE",
            "validation_passed": True,
        },
        {
            "patient_name": "Alice",
            "classification": "LEAD",
            "priority": "LOW",
            "ai_decision": "REVIEW",
            "validation_passed": False,
        },
        {
            "patient_name": "Bob",
            "classification": "PATIENT",
            "priority": "MEDIUM",
            "ai_decision": "APPROVE",
            "validation_passed": True,
        },
    ]

df = pd.DataFrame(records)

# -----------------------------
# Metrics
# -----------------------------
total_records = len(df)

processed_records = len(df)

high_priority = (
    len(df[df["priority"] == "HIGH"])
    if "priority" in df.columns
    else 0
)

validated = (
    len(df[df["validation_passed"] == True])
    if "validation_passed" in df.columns
    else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", total_records)
col2.metric("Processed", processed_records)
col3.metric("High Priority", high_priority)
col4.metric("Validated", validated)

st.divider()

# -----------------------------
# Charts
# -----------------------------
left, right = st.columns(2)

with left:

    st.subheader("Priority Distribution")

    if "priority" in df.columns:
        priority_chart = (
            df["priority"]
            .value_counts()
            .rename_axis("Priority")
            .reset_index(name="Count")
        )

        st.bar_chart(
            priority_chart.set_index("Priority")
        )

with right:

    st.subheader("Classification Distribution")

    if "classification" in df.columns:
        classification_chart = (
            df["classification"]
            .value_counts()
            .rename_axis("Classification")
            .reset_index(name="Count")
        )

        st.bar_chart(
            classification_chart.set_index("Classification")
        )

st.divider()

# -----------------------------
# Recent Records
# -----------------------------
st.subheader("Recent Records")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True,
)

st.divider()

# -----------------------------
# Quick Actions
# -----------------------------
st.subheader("Quick Actions")

c1, c2, c3 = st.columns(3)

with c1:
    st.button(
        "📋 View Records",
        use_container_width=True,
    )

with c2:

    uploaded_file = st.file_uploader(
        "📤 Choose CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        if st.button("🚀 Upload CSV"):

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file,
                    "text/csv"
                )
            }

            try:

                response = requests.post(
                    f"{API_URL}/pipeline/upload",
                    files=files,
                    timeout=REQUEST_TIMEOUT,
                )

                if response.status_code == 200:

                    data = response.json()

                    st.session_state["job_id"] = data["job_id"]

                    st.success("Upload Started")

                else:

                    st.error(response.text)

            except Exception as e:

                st.error(str(e))

    if "job_id" in st.session_state:

        try:
            job = get_job_status(st.session_state["job_id"])
            if job is not None:

                st.progress(job["progress"] / 100)

                st.write(job["message"])


    

                if job["status"] == "PROCESSING":


                 import time

                 time.sleep(3)

                 st.rerun()



                elif job["status"] == "COMPLETED":
                
                

                       st.progress(1.0)

                       st.success("✅ CSV Processed Successfully!")

                       st.balloons()

                       st.write("🎉 All records processed successfully.")

                       del st.session_state["job_id"]

                elif job["status"] == "FAILED":
    

                    st.error(job["message"])

                    del st.session_state["job_id"]





























        except Exception as e:

            st.error(str(e))


with c3:
    uploaded_pdf = st.file_uploader(
        "📤 Choose Healthcare PDF",
        type=["pdf"],
        key="healthcare_pdf",
    )
    if uploaded_pdf is not None:
        st.write(f"**File:** {uploaded_pdf.name}")
        st.write(f"**Size:** {uploaded_pdf.size / 1024:.1f} KB")
        if st.button("🚀 Process PDF"):
            files = {
                "file": (
                    uploaded_pdf.name,
                    uploaded_pdf,
                    "application/pdf",
                )
            }
            try:
                response = requests.post(
                    f"{API_URL}/pipeline/upload-pdf",
                    files=files,
                    timeout=REQUEST_TIMEOUT,
                )
                if response.status_code == 200:
                    data = response.json()
                    st.session_state["pdf_job_id"] = data["job_id"]
                    st.success("PDF processing started")
                else:
                    st.error(response.json().get("detail", response.text))
            except Exception as e:
                st.error(str(e))

    if "pdf_job_id" in st.session_state:
        try:
            job = get_job_status(st.session_state["pdf_job_id"])
            if job is not None:
                st.progress(job["progress"] / 100)
                st.write(job["message"])
                result = job.get("result")
                if result:
                    classification = result.get("classification") or {}
                    st.write(f"**Status:** {job['status']}")
                    st.write(
                        f"**Document category:** "
                        f"{classification.get('document_category', '-')}"
                    )
                    st.write(
                        f"**Document type:** "
                        f"{classification.get('document_type', '-')}"
                    )
                    st.write(
                        f"**Confidence:** "
                        f"{classification.get('confidence', 0):.2f}"
                    )
                    if classification.get("rejection_reason"):
                        st.error(classification["rejection_reason"])
                    if classification.get("requires_manual_review"):
                        st.warning("Manual review required")
                    if result.get("extraction"):
                        st.json(result["extraction"]["fields"])
                    st.write("**Processing timings:**")
                    st.json(result.get("timings_ms", {}))
                if job["status"] == "PROCESSING":
                    import time
                    time.sleep(3)
                    st.rerun()
                if job["status"] in {"COMPLETED", "FAILED"}:
                    del st.session_state["pdf_job_id"]
        except Exception as e:
            st.error(str(e))

    if st.button(
        "🔄 Refresh",
        use_container_width=True,
    ):
        st.rerun()

st.divider()

st.success("Dashboard Loaded Successfully")