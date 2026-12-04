# DocuMind AI — Smart PDF Document Assistant

A Streamlit application for uploading PDF documents, extracting text, asking questions, summarizing content, extracting key details, comparing documents, and saving chat history.

## Features

- Multiple PDF uploads with page and text statistics
- Page-aware text extraction using PyPDF
- Document Q&A with source-page context
- Brief, standard, and detailed summaries
- Key information extraction
- Two-document comparison
- SQLite-backed document metadata and conversation history
- PDF export for summaries and extracted information
- Local fallback mode when Gemini credentials are not configured

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10 or newer (Python 3.12 recommended)
- Internet connection for installing packages and using Gemini

## Installation (Windows PowerShell)

1. Extract the ZIP file.
2. Open PowerShell in the project folder.
3. Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

5. Optional Gemini setup:
   - Copy `.env.example` to `.env`.
   - Add your Gemini API key to `GEMINI_API_KEY`.
   - Keep `.env` private; never upload it to GitHub or share it.

6. Start the application:

```powershell
python -m streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Without a Gemini API key

The application can still extract PDF text, provide keyword-based passage retrieval, basic extractive summaries, heuristic key-detail extraction, and a vocabulary-based comparison. These fallback functions are deliberately labelled as local/basic results; they are not equivalent to generative AI.

## Important limitations

- Scanned/image-only PDFs may not contain selectable text. OCR is not built into this version; convert them to searchable PDFs before uploading.
- The local Q&A fallback retrieves relevant passages but does not generate a natural-language answer.
- The local comparison fallback compares recurring vocabulary, not meaning.
- Very large documents are clipped to a configurable context limit for Gemini requests.
- The app is designed as an internship demonstration, not as a secure multi-user production service. Do not upload confidential documents unless you have permission and have reviewed the data-handling requirements of your AI provider.

## Project structure

```text
Smart-PDF-Document-Assistant/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── modules/
│   ├── __init__.py
│   ├── pdf_processor.py
│   ├── ai_engine.py
│   ├── document_comparison.py
│   ├── database.py
│   └── export_manager.py
├── assets/
├── database/
├── sample_documents/
└── outputs/
```

## Testing checklist

- [ ] Start the Streamlit app
- [ ] Upload a text-based PDF
- [ ] Confirm page count and extracted character count
- [ ] Generate a summary
- [ ] Ask a question answered in the PDF and inspect cited page context
- [ ] Upload a second PDF and compare
- [ ] Extract key information
- [ ] Download an exported PDF
- [ ] Confirm chat history is saved after a Q&A
- [ ] Test an image-only/scanned PDF and confirm the limitation message

## Author / submission details

Replace this section with the student's verified name, institute, department, internship company, mentor, and submission date. Do not claim tests or approvals that have not actually occurred.
