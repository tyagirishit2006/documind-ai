import streamlit as st
from pathlib import Path
from modules.pdf_processor import extract_pdf, split_into_chunks, search_pdf
from modules.ai_engine import answer_question, summarize_text, extract_key_information
from modules.document_comparison import compare_documents
from modules.database import init_db, save_document, list_documents, save_chat, list_chats, clear_chats
from modules.export_manager import make_pdf_bytes

st.set_page_config(page_title="DocuMind AI", page_icon="📘", layout="wide")
init_db()


st.markdown("""
<style>
:root {
    --primary: #635bff;
    --ink: #172033;
    --muted: #718096;
    --line: #e8ebf2;
}

.stApp {
    background: #f6f7fb;
    color: var(--ink);
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] h2 {
    color: var(--primary);
    font-weight: 800;
}

.hero {
    padding: 36px;
    border: 1px solid #e7e8ff;
    border-radius: 22px;
    background: linear-gradient(120deg, #eeedff, #ffffff 75%);
    margin-bottom: 25px;
    box-shadow: 0 8px 28px rgba(30, 35, 90, 0.04);
}

.hero h1 {
    color: #20264a;
    font-size: 2.35rem;
    font-weight: 800;
    letter-spacing: -1px;
    margin: 0;
}

.hero p {
    color: #68718a;
    font-size: 1.05rem;
    margin-top: 12px;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid var(--line);
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(30, 35, 90, 0.03);
}

div[data-testid="stMetricValue"] {
    color: var(--primary);
    font-weight: 800;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}

.stButton button, .stDownloadButton button {
    border-radius: 10px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton button[kind="primary"] {
    background: var(--primary);
    border-color: var(--primary);
}

.stButton button:hover {
    border-color: var(--primary);
    color: var(--primary);
}

h1, h2, h3 {
    letter-spacing: -0.5px;
}

.small-muted {
    color: var(--muted);
    font-size: 0.88rem;
}


</style>
""", unsafe_allow_html=True)


if "docs" not in st.session_state:
    st.session_state.docs = {}
if "active_doc" not in st.session_state:
    st.session_state.active_doc = None
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("## 📘 DocuMind AI")
    st.caption("Understand documents. Find answers.")
    page = st.radio("Workspace", ["Overview", "Ask your PDF", "Summarize", "Compare PDFs", "Key information", "History"])
    st.divider()
    st.markdown("**Add documents**")
    uploads = st.file_uploader("Choose PDF files", type=["pdf"], accept_multiple_files=True)
    if uploads:
        for uploaded in uploads:
            if uploaded.name not in st.session_state.docs:
                try:
                    result = extract_pdf(uploaded.getvalue())
                    st.session_state.docs[uploaded.name] = result
                    save_document(uploaded.name, result["page_count"], result["char_count"])
                except Exception as exc:
                    st.error(f"Could not read {uploaded.name}: {exc}")
    if st.session_state.docs:
        names = list(st.session_state.docs.keys())
        selected = st.selectbox("Active document", names, index=names.index(st.session_state.active_doc) if st.session_state.active_doc in names else 0)
        st.session_state.active_doc = selected
        current = st.session_state.docs[selected]
        st.caption(f"{current['page_count']} pages · {current['char_count']:,} characters")
    else:
        st.info("Upload a PDF to begin.")

def require_doc():
    if not st.session_state.docs:
        st.warning("Upload at least one PDF using the sidebar to use this feature.")
        return None
    return st.session_state.docs[st.session_state.active_doc]

if page == "Overview":
    st.markdown('<div class="hero"><h1>Make every PDF easier to understand.</h1><p>Upload a document, ask questions, extract key details, and compare files in one focused workspace.</p></div>', unsafe_allow_html=True)
    docs = list(st.session_state.docs.items())
    c1,c2,c3 = st.columns(3)
    c1.metric("Documents in this session", len(docs))
    c2.metric("Total pages", sum(d["page_count"] for _,d in docs))
    c3.metric("Text extracted", f"{sum(d['char_count'] for _,d in docs):,} chars")
    st.subheader("Your workspace")
    if docs:
        for name, data in docs:
            with st.container(border=True):
                a,b = st.columns([4,1])
                a.markdown(f"**📄 {name}**")
                a.caption(f"{data['page_count']} pages · {data['char_count']:,} characters")
                if b.button("Open", key=f"open_{name}"):
                    st.session_state.active_doc = name
                    st.rerun()
    else:
        st.info("Start by uploading a PDF from the left sidebar.")
    st.subheader("What you can do")
    cols = st.columns(4)
    for col, icon, title, desc in zip(cols, ["💬","✍️","🔎","⚖️"], ["Ask questions","Summarize","Extract details","Compare files"], ["Get answers grounded in your PDF.","Turn long documents into clear notes.","Find names, dates and figures.","Review differences between two PDFs."]):
        with col:
            with st.container(border=True):
                st.markdown(f"### {icon} {title}")
                st.caption(desc)

elif page == "Ask your PDF":
    doc = require_doc()
    st.title("Ask your PDF")
    st.caption("Answers are based on the selected document. Page references are included when available.")
    if doc:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        question = st.chat_input("Ask something about this document...")
        if question:
            st.session_state.messages.append({"role":"user","content":question})
            with st.chat_message("user"): st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching the document..."):
                    chunks = split_into_chunks(doc["text"], doc["pages"])
                    answer = answer_question(question, chunks, st.session_state.messages[:-1])
                    st.markdown(answer)
            st.session_state.messages.append({"role":"assistant","content":answer})
            save_chat(st.session_state.active_doc, question, answer)

elif page == "Summarize":
    doc = require_doc()
    st.title("Document summary")
    if doc:

        st.subheader("🔎 Search inside this PDF")
        search_query = st.text_input(
            "Enter keywords to find in the document",
            placeholder="e.g. machine learning, methodology, conclusion",
            key="pdf_search_query"
        )

        if search_query:
            search_results = search_pdf(search_query, doc["pages"])

            if search_results:
                st.success(f"Found matches on {len(search_results)} page(s).")

                
                for result in search_results:
                    with st.expander(
                        f"📄 Page {result['page']} — "
                        f"{len(result['matched_keywords'])} matching keyword(s)"
                    ):
                        st.markdown(result["snippet"])

                        st.caption(
                            "Matched keywords: "
                            + ", ".join(result["matched_keywords"])
                        )

                        st.button(
                            f"Open original PDF — Page {result['page']}",
                            key=f"open_pdf_page_{result['page']}"
                        )

            else:
                st.warning("No matching keywords found. Try different search terms.")

        st.divider()

        length = st.select_slider("Summary length", options=["Brief","Standard","Detailed"], value="Standard")
        if st.button("Generate summary", type="primary"):
            with st.spinner("Preparing summary..."):
                summary = summarize_text(doc["text"], length)
            st.markdown(summary)
            st.download_button("Download summary as PDF", make_pdf_bytes("Document Summary", summary), "document-summary.pdf", "application/pdf")

elif page == "Compare PDFs":
    st.title("Compare two documents")
    if len(st.session_state.docs) < 2:
        st.info("Upload at least two PDFs in the sidebar to compare them.")
    else:
        names = list(st.session_state.docs.keys())
        left = st.selectbox("First document", names, key="compare_left")
        right = st.selectbox("Second document", [n for n in names if n != left], key="compare_right")
        if st.button("Compare documents", type="primary"):
            result = compare_documents(st.session_state.docs[left]["text"], st.session_state.docs[right]["text"])
            st.markdown(result)

elif page == "Key information":
    doc = require_doc()
    st.title("Key information")
    if doc and st.button("Extract key information", type="primary"):
        with st.spinner("Reviewing document..."):
            result = extract_key_information(doc["text"])
        st.markdown(result)
        st.download_button("Download extraction", make_pdf_bytes("Key Information", result), "key-information.pdf", "application/pdf")

elif page == "History":
    st.title("Conversation history")
    rows = list_chats()
    if not rows:
        st.info("No saved conversations yet.")
    else:
        for row in rows:
            with st.expander(f"{row['created_at']} · {row['document_name']}"):
                st.markdown(f"**Question:** {row['question']}")
                st.markdown(f"**Answer:** {row['answer']}")
        if st.button("Clear conversation history"):
            clear_chats()
            st.success("History cleared.")
            st.rerun()

st.sidebar.divider()
st.sidebar.caption("Local-first document workspace · AI features require an optional Gemini API key")
