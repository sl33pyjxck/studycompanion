import os
import fitz # PyMuPDF
from typing import List

def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a PDF file using PyMuPDF (fitz).
    
    Args:
        file_path (str): The absolute path to the PDF file.
        
    Returns:
        str: The extracted text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
    except Exception as e:
        # Avoid exposing stack trace to user, raising generic cleanly logged error
        raise RuntimeError(f"Failed to read PDF: {str(e)}")
        
    return text
