import streamlit as st
from multiagent import run_multiagent
from upload_indexer import add_uploaded_pdf_to_database


st.set_page_config(page_title="Research Agent", layout="wide")
st.title("Research Agent Chatbot")


# -----------------------------
# Sidebar controls
# -----------------------------
mode = st.sidebar.radio(
    "Choose mode",
    ["Auto", "Local PDFs", "Web Search"]
)

if mode == "Auto":
    selected_mode = "auto"
elif mode == "Local PDFs":
    selected_mode = "local"
else:
    selected_mode = "web"

st.sidebar.caption(f"Current mode: {mode}")

st.sidebar.markdown("---")
st.sidebar.subheader("Upload Research Paper")

uploaded_file = st.sidebar.file_uploader("Upload a PDF", type=["pdf"])

if uploaded_file:
    if st.sidebar.button("Add PDF to Database"):
        with st.sidebar:
            with st.spinner("Saving PDF and rebuilding index..."):
                try:
                    info = add_uploaded_pdf_to_database(uploaded_file)
                    st.session_state["active_pdf"] = info["file_name"]

                    st.success("PDF added to database")
                    st.write(f"Added: {info['file_name']}")

                except Exception as e:
                    st.error(f"Upload failed: {e}")


# -----------------------------
# Active PDF display
# -----------------------------
active_pdf = st.session_state.get("active_pdf", None)

if active_pdf:
    st.sidebar.success(f"Active PDF: {active_pdf}")
    st.sidebar.caption(
        "Questions like 'this paper' or 'this document' will use this PDF."
    )
else:
    st.sidebar.info("No active PDF selected yet.")


# -----------------------------
# Chat controls
# -----------------------------
st.sidebar.markdown("---")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()


# -----------------------------
# Chat history
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# -----------------------------
# Chat input
# -----------------------------
question = st.chat_input("Ask a research question...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    active_pdf = st.session_state.get("active_pdf", None)

    with st.chat_message("assistant"):
        with st.spinner("Researching..."):
            try:
                answer = run_multiagent(
                    question=question,
                    mode=selected_mode,
                    active_pdf=active_pdf
                )
            except Exception as e:
                answer = f"Error while generating answer: {e}"

            st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })