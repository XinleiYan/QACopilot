# streamlit run frontend\app.py
import streamlit as st

st.set_page_config(page_title="AI Copilot", layout="wide")

st.title("🤖 Enterprise Knowledge Copilot")

st.sidebar.title("📚 Navigation")
st.sidebar.info("AI Copilot System")

st.markdown("""
Welcome to the Enterprise QA Copilot.

### 🔹 Features

- 💬 Chat: Ask questions on enterprise knowledge
- 📂 Ingestion: Upload and process documents
- 📊 Evaluation: Measure RAG performance

### 📌 Instructions

Use the sidebar to navigate between modules.
""")
