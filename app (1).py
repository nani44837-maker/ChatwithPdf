
import hashlib
import io

import streamlit as st
import chromadb

from pypdf import PdfReader
from groq import Groq


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Chat with your PDF",
    page_icon="📄",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp,
[data-testid="stAppViewContainer"] {
    background: #F5F6F4 !important;
    color: #202823 !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    max-width: 850px;
    padding-top: 65px;
    padding-bottom: 100px;
}

footer {
    visibility: hidden;
}


/* RAG LABEL */

.rag-label {
    text-align: center;
    color: #527A61;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 15px;
}


/* MAIN HEADING */

.main-heading {
    text-align: center;
    font-size: 36px;
    font-weight: 700;
    letter-spacing: -1.2px;
    color: #202823;
    margin-bottom: 14px;
}


/* DESCRIPTION */

.description {
    text-align: center;
    font-size: 16px;
    line-height: 1.7;
    color: #707873;
    margin: 0 auto 34px auto;
    max-width: 600px;
}


/* UPLOAD LABEL */

.upload-label {
    font-size: 16px;
    font-weight: 600;
    color: #303A34;
    margin-bottom: 10px;
}


/* UPLOAD BOX */

[data-testid="stFileUploader"] {
    background: #F0F5F0 !important;
    border: 1.5px solid #C9D9CB !important;
    border-radius: 14px !important;
    padding: 18px !important;
}

[data-testid="stFileUploader"]:hover {
    background: #EAF2EA !important;
    border-color: #729879 !important;
}

[data-testid="stFileUploaderDropzone"] {
    background: transparent !important;
    border: none !important;
}


/* UPLOAD BUTTON */

[data-testid="stFileUploader"] button {
    background: #527A61 !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    border: 1px solid #527A61 !important;
    border-radius: 9px !important;
    font-size: 15px !important;
    font-weight: 600 !important;
    padding: 8px 20px !important;
    opacity: 1 !important;
}

[data-testid="stFileUploader"] button:hover {
    background: #3F654D !important;
    border-color: #3F654D !important;
}

[data-testid="stFileUploader"] button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}


/* UPLOAD INSTRUCTIONS */

[data-testid="stFileUploaderDropzoneInstructions"] {
    color: #45594A !important;
    font-size: 14px !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] span {
    color: #45594A !important;
}

[data-testid="stFileUploaderDropzone"] small {
    color: #68786B !important;
    font-size: 13px !important;
}


/* UPLOADED FILE */

[data-testid="stFileUploaderFile"] {
    background: #FFFFFF !important;
    border: 1px solid #DCE1DC !important;
    border-radius: 9px !important;
}

[data-testid="stFileUploaderFile"] * {
    color: #202823 !important;
}


/* INFORMATION CARD */

.info-card {
    background: #F0F2EF;
    border: 1px solid #E5E8E3;
    border-radius: 12px;
    padding: 20px;
    margin-top: 14px;
    text-align: center;
    color: #69736C;
    font-size: 15px;
    line-height: 1.7;
}


/* SUCCESS MESSAGE */

[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 15px !important;
}


/* CHAT MESSAGES */

[data-testid="stChatMessage"] {
    background: #FFFFFF !important;
    border: 1px solid #E7EAE6 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    margin-bottom: 12px !important;
}

[data-testid="stChatMessage"] p {
    color: #202823 !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
}


/* CHAT INPUT */

[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: #F5F6F4 !important;
    border-top: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] {
    background: #FFFFFF !important;
    border: 1.5px solid #C9D9CB !important;
    border-radius: 14px !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04) !important;
    overflow: hidden !important;
}

[data-testid="stChatInput"] > div {
    background: #FFFFFF !important;
}

[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] textarea:focus {
    background: #FFFFFF !important;
    color: #202823 !important;
    -webkit-text-fill-color: #202823 !important;
    font-size: 16px !important;
    font-family: 'Inter', sans-serif !important;
    caret-color: #527A61 !important;
    border: none !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #78847B !important;
    -webkit-text-fill-color: #78847B !important;
    opacity: 1 !important;
    font-size: 15px !important;
}

[data-testid="stChatInput"]:focus-within {
    border-color: #527A61 !important;
    box-shadow: 0 0 0 2px rgba(82,122,97,0.12) !important;
}


/* SEND BUTTON */

[data-testid="stChatInput"] button {
    background: #527A61 !important;
    color: #FFFFFF !important;
    border: 1px solid #527A61 !important;
    border-radius: 9px !important;
}

[data-testid="stChatInput"] button:hover {
    background: #3F654D !important;
    border-color: #3F654D !important;
}

[data-testid="stChatInput"] button svg {
    color: #FFFFFF !important;
}


/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #F0F2EF !important;
}

[data-testid="stSidebar"] * {
    font-size: 14px;
}


/* GENERAL BUTTONS */

.stButton button {
    border-radius: 9px;
    font-size: 15px;
}


/* FOOTER */

.footer-text {
    text-align: center;
    margin-top: 35px;
    color: #89918B;
    font-size: 14px;
    line-height: 1.6;
}


/* MOBILE RESPONSIVENESS */

@media (max-width: 768px) {

    [data-testid="stMainBlockContainer"] {
        padding: 35px 18px 100px 18px;
    }

    .main-heading {
        font-size: 29px;
    }

    .description {
        font-size: 15px;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================
# CHROMADB CLIENT
# ==========================================

@st.cache_resource
def get_chroma_client():
    return chromadb.Client()


client = get_chroma_client()


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_pdf_hash" not in st.session_state:
    st.session_state.active_pdf_hash = None

if "collection" not in st.session_state:
    st.session_state.collection = None

if "page_count" not in st.session_state:
    st.session_state.page_count = 0


# ==========================================
# PDF EXTRACTION
# ==========================================

def extract_pdf_text(pdf_bytes):

    reader = PdfReader(io.BytesIO(pdf_bytes))

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():

            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


# ==========================================
# TEXT CHUNKING
# ==========================================

def create_chunks(pages, chunk_size=1000, overlap=150):

    chunks = []

    for page in pages:

        text = page["text"]

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:

                chunks.append({
                    "text": chunk,
                    "page": page["page"]
                })

            start += chunk_size - overlap

    return chunks


# ==========================================
# STORE PDF IN CHROMADB
# ==========================================

def store_pdf(chunks, pdf_hash):

    collection_name = "pdf_" + pdf_hash[:20]

    collection = client.get_or_create_collection(
        name=collection_name
    )

    if collection.count() == 0:

        for i in range(0, len(chunks), 100):

            batch = chunks[i:i + 100]

            collection.add(

                ids=[
                    f"chunk_{i+j}"
                    for j in range(len(batch))
                ],

                documents=[
                    item["text"]
                    for item in batch
                ],

                metadatas=[
                    {"page": item["page"]}
                    for item in batch
                ]
            )

    return collection


# ==========================================
# SEARCH PDF CONTENT
# ==========================================

def search_pdf(collection, question):

    count = collection.count()

    if count == 0:
        return "", []

    results = collection.query(

        query_texts=[question],

        n_results=min(4, count)

    )

    documents = results["documents"][0]

    metadatas = results["metadatas"][0]

    context = ""

    source_pages = set()

    for document, metadata in zip(documents, metadatas):

        page = metadata["page"]

        source_pages.add(page)

        context += f"""
Page {page}:

{document}

"""

    return context, sorted(source_pages)


# ==========================================
# GENERATE AI ANSWER USING GROQ
# ==========================================

def generate_answer(question, context, history):

    groq_client = Groq(api_key=st.secrets["GROQ_API_KEY"])

    messages = [

        {
            "role": "system",

            "content": """
You are an intelligent PDF assistant.

Answer questions using only the provided PDF context.

Rules:

1. Give accurate and clear answers.
2. Never invent information.
3. If information is unavailable, say:
   This information is not available in the uploaded PDF.
4. Explain difficult concepts in simple English.
5. Use headings and bullet points when useful.
6. Be concise but informative.
"""
        }

    ]

    for message in history[-6:]:

        messages.append({

            "role": message["role"],

            "content": message["content"]

        })

    messages.append({

        "role": "user",

        "content": f"""
PDF CONTEXT:

{context}

QUESTION:

{question}

Answer based on the PDF.
"""

    })

    # UPDATED GROQ MODEL

    response = groq_client.chat.completions.create(

        model="openai/gpt-oss-120b",

        messages=messages,

        temperature=0.2,

        max_tokens=1500

    )

    return response.choices[0].message.content


# ==========================================
# MAIN APPLICATION UI
# ==========================================

st.markdown(
    '<div class="rag-label">RAG · Retrieval-Augmented Generation</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="main-heading">Chat with your PDF</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="description">
Upload a PDF and ask as many questions as you like.
Answers come only from your document.
If it isn't there, the app says so.
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR SETTINGS
# ==========================================

# Read the API key from Streamlit secrets.
# The actual key belongs in .streamlit/secrets.toml, not in this Python file.
has_groq_key = (
    "GROQ_API_KEY" in st.secrets
    and bool(st.secrets["GROQ_API_KEY"])
)

with st.sidebar:

    st.title("Settings")

    if has_groq_key:
        st.success("Groq API key loaded securely.")
    else:
        st.warning(
            "Groq API key not found. Add GROQ_API_KEY to "
            ".streamlit/secrets.toml, then restart the app."
        )

    st.divider()

    st.subheader("About")

    st.write("""
    Powered by:

    - Python
    - Streamlit
    - PyPDF
    - ChromaDB
    - Groq AI
    """)

    if st.button("Clear conversation", use_container_width=True):

        st.session_state.messages = []

        st.rerun()


# ==========================================
# PDF UPLOAD SECTION
# ==========================================

st.markdown(
    '<div class="upload-label">Upload your PDF</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(

    "Upload",

    type=["pdf"],

    label_visibility="collapsed"

)


# ==========================================
# PROCESS UPLOADED PDF
# ==========================================

if uploaded_file:

    pdf_bytes = uploaded_file.getvalue()

    pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()

    if st.session_state.active_pdf_hash != pdf_hash:

        with st.spinner("Reading → Cutting → Storing PDF..."):

            try:

                pages = extract_pdf_text(pdf_bytes)

                if not pages:

                    st.error(
                        "No readable text found. "
                        "Scanned PDFs require OCR."
                    )

                    st.stop()

                chunks = create_chunks(pages)

                collection = store_pdf(
                    chunks,
                    pdf_hash
                )

                st.session_state.collection = collection

                st.session_state.active_pdf_hash = pdf_hash

                st.session_state.page_count = len(pages)

                st.session_state.messages = []

            except Exception as e:

                st.error(f"PDF processing failed: {e}")

                st.stop()

    collection = st.session_state.collection

    st.success(
        f"PDF ready! {st.session_state.page_count} pages processed."
    )

    st.caption(f"Document: {uploaded_file.name}")

    st.divider()


    # ======================================
    # CHAT SECTION
    # ======================================

    st.subheader("Ask your document")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])


    # ======================================
    # CHAT INPUT
    # ======================================

    question = st.chat_input(
        "Ask anything about your PDF..."
    )

    if question:

        with st.chat_message("user"):

            st.markdown(question)

        try:

            with st.spinner("Searching your PDF..."):

                context, source_pages = search_pdf(
                    collection,
                    question
                )

                if not context:

                    answer = "No readable content was found."

                elif not has_groq_key:

                    answer = None

                    st.error(
                        "Groq API key is missing. Add it to "
                        ".streamlit/secrets.toml and restart the app."
                    )

                else:

                    answer = generate_answer(

                        question,

                        context,

                        st.session_state.messages

                    )

                    if source_pages:

                        answer += (
                            "\n\n**Source pages:** "
                            + ", ".join(
                                map(str, source_pages)
                            )
                        )

            if answer:

                with st.chat_message("assistant"):

                    st.markdown(answer)

                st.session_state.messages.append({

                    "role": "user",

                    "content": question

                })

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer

                })

        except Exception as e:

            st.error(f"Something went wrong: {e}")


else:

    st.markdown("""
    <div class="info-card">
    Upload a PDF above to get started.
    College notes, a company policy, a story;
    anything with real text.
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer-text">
Read → Cut → Store → Search → Ask · Built with RAG by Error Makes Clever
</div>
""", unsafe_allow_html=True)
