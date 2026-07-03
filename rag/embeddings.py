from langchain_community.embeddings import HuggingFaceEmbeddings

_embeddings_model = None

def get_embeddings_model() -> HuggingFaceEmbeddings:
    """
    Load and cache the Sentence Transformers embedding model 'all-MiniLM-L6-v2'.
    
    Returns:
        HuggingFaceEmbeddings: The embedding model wrapper.
    """
    global _embeddings_model
    if _embeddings_model is None:
        try:
            # We initialize using LangChain's HuggingFaceEmbeddings wrapper.
            # Using cpu as local machine configuration might not support cuda.
            _embeddings_model = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load sentence-transformers/all-MiniLM-L6-v2 model: {str(e)}")
            
    return _embeddings_model
