import os

GROQ_MODEL = "qwen/qwen3-32b"

_MIN_PROMPT_LENGTH = 10
_MAX_PROMPT_LENGTH = 100000

def has_system_api_key() -> bool:
    return bool(os.environ.get("GROQ_API_KEY"))

def get_api_key() -> str:
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please ensure the .env file exists in the root directory "
            "and contains GROQ_API_KEY=your_key."
        )
    return api_key

def validate_prompt_input(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Prompt content cannot be empty.")
    if len(cleaned) < _MIN_PROMPT_LENGTH:
        raise ValueError(f"Prompt content too short ({len(cleaned)} chars). Minimum is {_MIN_PROMPT_LENGTH}.")
    if len(cleaned) > _MAX_PROMPT_LENGTH:
        raise ValueError(f"Prompt content too long ({len(cleaned)} chars). Maximum is {_MAX_PROMPT_LENGTH}.")
    return cleaned

def sanitize_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#x27;")
    )
