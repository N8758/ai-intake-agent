import streamlit as st


def render_sidebar():
    with st.sidebar:

        st.title("🤖 AI Agent Pipeline")

        st.caption(
            "Healthcare Lead Processing"
        )

        st.divider()

        st.markdown("### 📊 Dashboard")

        st.page_link(
            "pages/1_Dashboard.py",
            label="Dashboard",
            icon="🏠",
        )

        st.page_link(
            "pages/2_Records.py",
            label="Records",
            icon="📋",
        )

        st.page_link(
            "pages/3_Agent_Reasoning.py",
            label="Agent Reasoning",
            icon="🧠",
        )

        st.page_link(
            "pages/4_Generated_Messages.py",
            label="Generated Messages",
            icon="💬",
        )

        st.page_link(
            "pages/5_CRM_Output.py",
            label="CRM Output",
            icon="📤",
        )

        st.page_link(
            "pages/6_Logs.py",
            label="Processing Logs",
            icon="📑",
        )

        st.divider()

        st.markdown("### ℹ️ System")

        st.success("Backend Connected")

        st.write("**Version**")
        st.caption("v1.0.0")

        st.write("**Framework**")
        st.caption("FastAPI + Streamlit")

        st.write("**Database**")
        st.caption("SQLite")

        st.write("**AI Provider**")
        st.caption("Gemini / Groq")

        st.divider()

        st.info(
            "AI Agent Pipeline Dashboard"
        )

        st.caption(
            "© 2026 Nilesh Pulate"
        )