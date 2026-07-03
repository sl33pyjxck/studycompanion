from typing import List
from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS

def retrieve_context(vectorstore: FAISS, query: str, k: int = 5) -> List[Document]:
    """
    Query the FAISS vector database to retrieve the top K most relevant text chunks.
    
    Args:
        vectorstore (FAISS): Loaded FAISS vector store database.
        query (str): Search query or target topic.
        k (int): Number of relevant document chunks to return.
        
    Returns:
        List[Document]: List of retrieved LangChain Document objects.
    """
    try:
        # Search FAISS vector store using similarity search
        docs = vectorstore.similarity_search(query, k=k)
        return docs
    except Exception as e:
        raise RuntimeError(f"FAISS search failed: {str(e)}")
