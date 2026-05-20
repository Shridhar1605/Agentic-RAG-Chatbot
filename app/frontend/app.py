import streamlit as st
import requests

st.title("Agentic Hybrid RAG")

# Upload section
uploaded_file = st.file_uploader("Upload PDF", type="pdf")
if uploaded_file:
    files = {
        "file": (uploaded_file.name, uploaded_file, "application/pdf")
    }

    response = requests.post(
        "http://localhost:8000/upload",
        files=files
    )
    st.success("Uploaded")

# Chat section

query = st.text_input("Ask question")
if st.button("Send"):
    response = requests.post(
        "http://localhost:8000/chat",
        json={"question": query}

    )
    st.write(response.json()["answer"])