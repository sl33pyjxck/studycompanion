# Study Companion (RAG) - Project Requirements

## Overview

Study Companion is a Retrieval-Augmented Generation (RAG) application that allows students to upload PDF study notes and automatically generate:

* Multiple Choice Questions (MCQs)
* Short-answer questions
* Topic summaries (optional)
* Flashcards

The AI must generate questions **only from the uploaded notes**.

\---

# Functional Requirements

## User Features

* Upload one or more PDF files.
* View uploaded documents.
* Generate MCQs.
* Generate short-answer questions.
* Choose difficulty (Easy, Medium, Hard).
* Download generated questions (optional).

## RAG Pipeline

1. Extract text from uploaded PDFs.
2. Clean extracted text.
3. Split text into chunks.
4. Generate embeddings.
5. Store embeddings in a vector database.
6. Retrieve relevant chunks based on the generation request.
7. Send retrieved context to the LLM.
8. Generate questions grounded only in retrieved content.

## Question Generation

### MCQs

Each MCQ should include:

* Question
* Four options
* Correct answer

### Short Questions

Each should include:

* Question
* Model answer

## Non-Functional Requirements

* Fast response (<10 seconds for normal-sized notes)
* Prevent hallucinations by restricting generation to retrieved context.
* Support multiple PDFs.
* Modular backend design.

## Suggested Folder Structure

```text
study-companion/
│
├── app.py
├── requirements.txt
├── uploads/
├── data/
├── vectorstore/
├── utils/
│   ├── pdf\_loader.py
│   ├── chunker.py
│   ├── embeddings.py
│   ├── retriever.py
│   └── generator.py
└── README.md
```

## Core Workflow

```text
Upload PDF
    ↓
Extract Text
    ↓
Chunk Text
    ↓
Create Embeddings
    ↓
Store in Vector DB
    ↓
Retrieve Relevant Chunks
    ↓
LLM Generates Questions
    ↓
Display Quiz
```

## Future Enhancements

* Flashcards
* Fill-in-the-blanks
* Mock exams
* Chat with notes
* Quiz scoring
* Weak-topic tracking
* Spaced repetition



\---

# Recommended Tech Stack

## Frontend

* **Framework:** Streamlit
* **Language:** Python
* **Purpose:** Simple and interactive web interface for uploading PDFs, selecting difficulty, and displaying generated questions.

## Backend

* **Language:** Python 3.11+
* **Framework:** LangChain (RAG orchestration)
* **LLM:** Gemini API
* **Embedding Model:** Sentence Transformers (`all-MiniLM-L6-v2`)

## Database

* **Vector Database:** FAISS (stores embeddings for semantic search)
* **File Storage:** Local `uploads/` directory

\---

# Recommended Python Libraries

|Library|Purpose|
|-|-|
|streamlit|Frontend web interface|
|langchain|Build and manage the RAG pipeline|
|google-generativeai|Connect to Gemini API|
|sentence-transformers|Generate text embeddings|
|faiss-cpu|Store and search vector embeddings|
|pymupdf (fitz)|Extract text from PDFs|
|pypdf|Alternative PDF reader|
|python-dotenv|Manage API keys using `.env`|
|numpy|Numerical operations|
|pandas|Data handling (future analytics/export)|
|tiktoken (optional)|Estimate token counts|
|uuid|Generate unique IDs for uploaded documents|



