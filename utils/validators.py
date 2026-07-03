import re

def validate_extracted_text(text: str) -> bool:
    """
    Validate that the extracted text is meaningful and readable.
    
    Conditions for validation:
    1. Text is not empty or whitespace only.
    2. Text contains at least 3 alphabetic/alphanumeric words.
    3. Extracted text has minimum length of 15 characters (excluding whitespace).
    
    Args:
        text (str): The raw text extracted from a document or image.
        
    Returns:
        bool: True if valid, False otherwise.
    """
    if not text:
        return False
        
    cleaned = text.strip()
    if not cleaned:
        return False
        
    # Count words with alphanumeric characters
    words = [w for w in cleaned.split() if re.search(r'\w', w)]
    if len(words) < 3:
        return False
        
    # Remove all whitespace and check length
    no_whitespace = re.sub(r'\s+', '', cleaned)
    if len(no_whitespace) < 15:
        return False
        
    return True
