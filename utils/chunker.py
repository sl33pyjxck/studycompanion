import re
from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter

def clean_text(text: str) -> str:
    """
    Clean extracted text by removing extra whitespaces, normalizing line breaks, 
    and retaining readable characters.
    """
    if not text:
        return ""
        
    # Replace multiple newlines/carriage returns with a single newline
    text = re.sub(r'[\r\n]+', '\n', text)
    # Replace multiple spaces with a single space
    text = re.sub(r'[ \t]+', ' ', text)
    # Strip leading/trailing whitespaces from each line
    lines = [line.strip() for line in text.split('\n')]
    # Filter out empty lines and join
    cleaned = "\n".join([line for line in lines if line])
    
    return cleaned

def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> List[str]:
    """
    Split text into chunks using LangChain's RecursiveCharacterTextSplitter.
    
    Args:
        text (str): Cleaned text.
        chunk_size (int): Max character count per chunk.
        chunk_overlap (int): Overlap size between adjacent chunks.
        
    Returns:
        List[str]: List of text chunks.
    """
    cleaned = clean_text(text)
    if not cleaned:
        return []
        
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    return splitter.split_text(cleaned)
