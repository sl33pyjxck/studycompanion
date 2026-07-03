import os
from typing import List, Tuple
from langchain_community.vectorstores import FAISS
from rag.embeddings import get_embeddings_model
from utils.chunker import chunk_text

# Local vector store default location
VECTORSTORE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "vectorstore"))

def ingest_document_text(text: str, doc_id: str, chunk_size: int = 500, chunk_overlap: int = 50) -> FAISS:
    """
    Clean, split, embed, and store document text into a FAISS vector database.
    
    Args:
        text (str): Extracted text.
        doc_id (str): Unique document identifier.
        chunk_size (int): Max size of a text chunk.
        chunk_overlap (int): Overlap of chunks.
        
    Returns:
        FAISS: The initialized vector store.
    """
    # 1. Chunk Text
    chunks = chunk_text(text, chunk_size, chunk_overlap)
    if not chunks:
        raise ValueError("Document contains no valid text to ingest.")
        
    # Prepare metadata containing document identifier for future source references
    metadatas = [{"source": doc_id, "chunk_index": idx} for idx in range(len(chunks))]
    
    # 2. Get Embeddings Model
    embeddings = get_embeddings_model()
    
    # 3. Create FAISS Vector Store
    vectorstore = FAISS.from_texts(
        texts=chunks,
        embedding=embeddings,
        metadatas=metadatas
    )
    
    return vectorstore

def save_vector_store(vectorstore: FAISS, folder_name: str = "study_index") -> str:
    """
    Save the FAISS vector database locally to the vectorstore/ directory.
    """
    os.makedirs(VECTORSTORE_DIR, exist_ok=True)
    save_path = os.path.join(VECTORSTORE_DIR, folder_name)
    vectorstore.save_local(save_path)
    return save_path

def load_vector_store(folder_name: str = "study_index") -> FAISS:
    """
    Load the FAISS vector database from the vectorstore/ directory.
    """
    save_path = os.path.join(VECTORSTORE_DIR, folder_name)
    if not os.path.exists(save_path):
        raise FileNotFoundError(f"No saved vector store found at: {save_path}")
        
    embeddings = get_embeddings_model()
    return FAISS.load_local(save_path, embeddings, allow_dangerous_deserialization=True)
