import os
from PIL import Image

# EasyOCR can be slow to import, load on demand or handle errors gracefully.
_easyocr_reader = None

def get_ocr_reader():
    """
    Get or initialize the EasyOCR reader.
    """
    global _easyocr_reader
    if _easyocr_reader is None:
        try:
            import easyocr
            # We initialize EasyOCR reader for English language.
            # Using cpu=True to prevent CUDA initialization crashes on machines without GPUs.
            # In a production context, easyocr downloads models on the first run.
            _easyocr_reader = easyocr.Reader(['en'], gpu=False)
        except Exception as e:
            raise ImportError(f"Could not initialize EasyOCR. Please ensure it is installed correctly: {str(e)}")
    return _easyocr_reader

def extract_text_from_image(file_path: str) -> str:
    """
    Extract text from an image (PNG, JPG, JPEG) using OCR.
    
    Args:
        file_path (str): The absolute path to the image.
        
    Returns:
        str: The extracted text.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Image file not found: {file_path}")
        
    try:
        # Validate that the image can be opened by PIL
        with Image.open(file_path) as img:
            img.verify()
    except Exception as e:
        raise ValueError(f"Invalid image file: {str(e)}")
        
    try:
        reader = get_ocr_reader()
        # easyocr readtext can accept a file path directly and returns detailed output.
        # detail=0 returns only the text.
        results = reader.readtext(file_path, detail=0)
        text = " ".join(results)
        return text
    except Exception as e:
        raise RuntimeError(f"OCR processing failed: {str(e)}")
