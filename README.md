# Study Companion (RAG)

An intuitive, responsive, and modern AI-powered Study Companion application that allows students to upload their study material and instantly generate learning resources using Retrieval-Augmented Generation (RAG) powered by the **Groq API**.

## Features

- **Document Processing**: Supports PDF documents and image files (PNG, JPG, JPEG) using OCR (EasyOCR).
- **Text Validation**: Protects against empty/poor quality uploads.
- **Ingestion Pipeline**: Text Cleaning → Segmentation (LangChain RecursiveTextSplitter) → Semantic Embeddings (`all-MiniLM-L6-v2`) → Vector Database (`FAISS`).
- **Educational Tools**:
  - **Flashcards**: Interactive study cards with question and answers.
  - **MCQs**: Multiple-choice testing with real-time answer verification.
  - **Short Answers**: Essay-style questions with model answers.
  - **Summaries**: Auto-generated structured study outlines.
- **Customizable Difficulty**: Choose between Easy, Medium, and Hard.

## Tech Stack

- **Frontend**: Streamlit
- **RAG Orchestrator**: LangChain
- **Vector DB**: FAISS
- **Embeddings**: Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM**: Groq Qwen 3 32B (`qwen/qwen3-32b`)
- **PDF Extraction**: PyMuPDF
- **OCR Engine**: EasyOCR

## Project Structure

```text
study-companion/
│
├── app.py
├── requirements.txt
├── groqq.env
├── .env.example
├── README.md
├── uploads/
├── vectorstore/
│
├── rag/
│   ├── ingest.py
│   ├── embeddings.py
│   ├── retriever.py
│   ├── generator.py
│   └── prompts.py
│
├── utils/
│   ├── pdf_loader.py
│   ├── image_loader.py
│   ├── validators.py
│   ├── chunker.py
│   └── helpers.py
│
└── frontend/
    └── ui.py
```

## Setup & Installation

1. **Clone the Repository** and navigate to the project directory.

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API Keys**:
   Create a file named `groqq.env` in the root directory (same folder as `app.py`) and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. **Run the Application**:
   ```bash
   streamlit run app.py
   ```

## Future Improvements

- Fill-in-the-blanks generation
- Interactive PDF side-by-side study chat
- Spaced repetition schedules
- Analytical quiz scoring dashboards
