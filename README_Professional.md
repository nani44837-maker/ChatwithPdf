<div align="center">

# Chat with PDF

### Ask questions. Retrieve relevant context. Get answers grounded in your document.

A lightweight Retrieval-Augmented Generation (RAG) application that lets users upload a PDF and ask natural-language questions about its contents.

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Open%20App-2E8B57?style=for-the-badge)](https://chatwithpdf-nani.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)

</div>

---

## Overview

**Chat with PDF** turns a static PDF into an interactive question-answering experience. Instead of manually searching through pages, users can upload a document, ask questions in plain English, and receive responses generated from relevant passages retrieved from that document.

The application follows a RAG workflow:

1. Extract readable text from the uploaded PDF.
2. Split the extracted text into overlapping chunks.
3. Store the chunks and page metadata in ChromaDB.
4. Retrieve the most relevant chunks for each question.
5. Send the retrieved context to the Groq API to generate a context-grounded response.
6. Display the answer with the source page numbers.

The assistant is instructed to say when the requested information is not available in the retrieved PDF context rather than inventing an answer.

## Live Demo

**[Launch Chat with PDF](https://chatwithpdf-nani.streamlit.app/)**

Upload a text-based PDF, wait for processing to finish, and ask a question using the chat input.

## Key Features

- **PDF upload and text extraction** — accepts PDF files and extracts selectable text page by page using PyPDF.
- **Overlapping text chunking** — splits extracted text into chunks of approximately 1,000 characters with 150 characters of overlap.
- **Vector-based retrieval** — uses ChromaDB to index document chunks and retrieve relevant passages for a question.
- **Context-grounded answers** — uses the retrieved PDF context as the basis for answer generation through the Groq API.
- **Source page references** — includes the page numbers associated with the retrieved passages.
- **Conversational interface** — provides a Streamlit chat UI and retains recent conversation context during the active session.
- **Secure API configuration** — reads the Groq API key from Streamlit secrets instead of hardcoding it in the application.
- **Document-aware processing** — uses a SHA-256 hash to identify the currently uploaded PDF and avoid reprocessing the same file during the active app session.

## Technology Stack

| Technology | Role |
|---|---|
| Python | Application logic |
| Streamlit | Web application and chat interface |
| PyPDF | PDF text extraction |
| ChromaDB | Chunk storage and similarity retrieval |
| Groq API | LLM-powered answer generation |
| `openai/gpt-oss-120b` | Configured generation model |

## Architecture

```text
                  ┌─────────────────────┐
                  │     User uploads    │
                  │        a PDF        │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │   PDF text          │
                  │   extraction        │
                  │      (PyPDF)         │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │   Text chunking     │
                  │  1,000 chars        │
                  │  150-char overlap   │
                  └──────────┬──────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │   ChromaDB          │
                  │   chunk storage     │
                  │   + page metadata   │
                  └──────────┬──────────┘
                             │
       User question         │
             │               │
             ▼               ▼
       ┌─────────────────────────────┐
       │ Retrieve up to 4 relevant  │
       │ document chunks            │
       └──────────────┬──────────────┘
                      │
                      ▼
       ┌─────────────────────────────┐
       │ Groq API                   │
       │ Context + question         │
       │ + recent conversation      │
       └──────────────┬──────────────┘
                      │
                      ▼
       ┌─────────────────────────────┐
       │ Answer with source pages   │
       └─────────────────────────────┘
```

## How Retrieval Works

The current implementation uses the following processing settings:

| Parameter | Current value |
|---|---:|
| Chunk size | 1,000 characters |
| Chunk overlap | 150 characters |
| Maximum retrieved chunks | 4 |
| ChromaDB insertion batch size | 100 chunks |
| Conversation history passed to the model | Last 6 messages |
| Generation temperature | 0.2 |
| Maximum generated tokens | 1,500 |

ChromaDB's collection query uses its configured/default embedding function to retrieve relevant chunks. Each stored chunk includes its original PDF page number as metadata, which is used to show source references in the chat response.

## Getting Started

### Prerequisites

- Python 3.9 or later
- A Groq API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/nani44837-maker/ChatwithPdf.git
cd ChatwithPdf
```

If the application files are kept inside a `chatwithpdf/` directory, move into that directory before running the commands below:

```bash
cd chatwithpdf
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

If you are creating the dependency file manually, use:

```text
streamlit
pypdf
chromadb
groq
pysqlite3-binary; sys_platform == "linux"
```

Save it with the exact filename `requirements.txt`.

### 3. Configure the Groq API key

Create the Streamlit secrets directory and file:

```text
.streamlit/
└── secrets.toml
```

Add your API key to `.streamlit/secrets.toml`:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

Replace the placeholder with your own key.

**Never commit your real `secrets.toml` file or expose your API key in source code.**

Add this entry to `.gitignore`:

```gitignore
.streamlit/secrets.toml
__pycache__/
*.py[cod]
```

For Streamlit Community Cloud, add `GROQ_API_KEY` in the app's **Settings → Secrets** section.

### 4. Run the application

From the directory containing `app.py`, run:

```bash
streamlit run app.py
```

Open the local URL printed in your terminal.

## Project Structure

Recommended repository layout:

```text
ChatwithPdf/
│
├── chatwithpdf/
│   ├── app.py
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

Keep secrets local in `chatwithpdf/.streamlit/secrets.toml` when running the app locally. Do not add that file to Git.

If you prefer to keep `app.py` and `requirements.txt` in the repository root, update the commands and Streamlit deployment entrypoint accordingly.

## Deployment

The application is deployed using **Streamlit Community Cloud**.

To deploy your own copy:

1. Push the project to a GitHub repository.
2. Sign in to Streamlit Community Cloud.
3. Create a new app and connect the repository.
4. Select the branch and the correct application entrypoint (`chatwithpdf/app.py` if using the recommended folder layout).
5. Add `GROQ_API_KEY` under the app's Secrets settings.
6. Deploy the app and review the logs if dependency installation or startup fails.

## Limitations

- **Text-based PDFs:** The current extraction flow reads selectable PDF text. Scanned or image-only PDFs require an OCR step, which is not currently implemented.
- **Temporary vector storage:** The app creates a ChromaDB in-memory client. Indexed document data is not designed to persist across application restarts.
- **Retrieval scope:** The current implementation retrieves at most four chunks per question. Relevant information outside those chunks may not be included in the model context.
- **Answer reliability:** Responses depend on the quality of PDF extraction and retrieval. Always verify important information against the original document.
- **External API processing:** Retrieved document context and the question are sent to the Groq API to generate an answer. Do not upload confidential or sensitive documents unless you are authorized to share that content with the service.

## Security Notes

- Store API credentials in Streamlit secrets.
- Keep `.streamlit/secrets.toml` out of version control.
- Do not commit API keys, tokens, or private documents.
- Rotate the Groq API key immediately if it is accidentally exposed.

## Future Improvements

Potential next steps for the project:

- Add OCR support for scanned PDFs.
- Support multiple-document search.
- Add persistent vector storage.
- Add configurable chunking and retrieval settings.
- Add automated tests for PDF extraction, chunking, and retrieval.
- Improve evaluation of answer relevance and factual grounding.

## Author

**C. Santhosh**

- GitHub: [nani44837-maker](https://github.com/nani44837-maker)
- Repository: [ChatwithPdf](https://github.com/nani44837-maker/ChatwithPdf)
- Live Application: [Chat with PDF](https://chatwithpdf-nani.streamlit.app/)

---

<div align="center">

Built with Python, Streamlit, ChromaDB, PyPDF, and Groq.

</div>
