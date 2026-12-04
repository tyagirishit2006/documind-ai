# DocuMind AI — Smart PDF Document Assistant

**Understand documents. Find answers. Save time.**

DocuMind AI is a Python and Streamlit-based document assistant that helps users explore, search, summarize, and compare PDF documents through an intuitive web interface.

## 🚀 Live Demo

**Try DocuMind AI:**  
https://documind-ai-tyagirishit2006.streamlit.app/

**GitHub Repository:**  
https://github.com/tyagirishit2006/documind-ai

## ✨ Features

- **PDF Upload & Extraction:** Upload PDF documents and extract their text page by page.
- **Ask Your PDF:** Ask questions and retrieve relevant information from your documents.
- **Advanced PDF Search:** Search for keywords, view matching pages, and see highlighted matches in relevant text excerpts.
- **Document Summarization:** Generate brief, standard, and detailed summaries.
- **PDF Comparison:** Compare two PDF documents to examine their differences.
- **Key Information Extraction:** Identify important information from document content.
- **Chat History:** Access previous document conversations.
- **PDF Export:** Download generated summaries and supported outputs as PDF files.
- **Interactive Interface:** Navigate features through a clean Streamlit dashboard.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application and user interface |
| PyPDF | PDF text extraction |
| SQLite | Local database and history management |
| HTML / CSS | Interface styling |
| Git & GitHub | Version control and source code hosting |
| Streamlit Community Cloud | Application deployment |

## 📂 Project Structure

```text
Smart-PDF-Document-Assistant/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── assets/
│   └── styles.css
│
├── database/
│   └── .gitkeep
│
├── modules/
│   ├── __init__.py
│   ├── ai_engine.py
│   ├── database.py
│   ├── document_comparison.py
│   ├── export_manager.py
│   └── pdf_processor.py
│
├── outputs/
│   └── .gitkeep
│
└── sample_documents/
    └── README.txt
```

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/tyagirishit2006/documind-ai.git
```

### 2. Open the project directory

```bash
cd documind-ai
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open the local application at:

```text
http://localhost:8501
```

## ⚙️ How It Works

1. Upload one or more PDF documents.
2. Select a document from the sidebar.
3. Choose a feature such as Ask your PDF, Summarize, Compare PDFs, or Key Information.
4. Search for keywords or retrieve relevant document information.
5. Review the results and download supported PDF outputs.

## 📌 Important Notes

- The question-answering functionality uses local document retrieval rather than a paid external generative AI API.
- Search results depend on the quality and availability of extracted PDF text.
- Scanned image-only PDFs may require OCR before their text can be searched.
- Avoid uploading confidential or sensitive documents to a publicly hosted application.
- The deployed application's local database and temporary files should not be treated as permanent storage.

## 🔮 Future Enhancements

- OCR support for scanned PDF documents.
- More advanced semantic search.
- Improved document navigation and page previews.
- Additional export formats.
- Enhanced document analysis and retrieval capabilities.

## 👨‍💻 Developer

**Rishit Tyagi**

B.Tech — Computer Science and Engineering (Artificial Intelligence and Machine Learning)

GitHub: https://github.com/tyagirishit2006

## 📄 License

This project is available for educational and portfolio purposes. A formal open-source license can be added separately if desired.

---

**DocuMind AI — Making document understanding simpler.**