import os
import uuid
import pandas as pd
from typing import Dict, Any

def generate_session_id() -> str:
    """
    Generate a unique session identifier.
    """
    return str(uuid.uuid4())

def ensure_directory_exists(directory_path: str) -> None:
    """
    Utility to check and create folder structures safely.
    """
    if not os.path.exists(directory_path):
        os.makedirs(directory_path, exist_ok=True)
