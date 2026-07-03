import os
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from rag.retriever import retrieve_context
import rag.prompts as prompts

# Force load api key from groqq.env (located in project root)
ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "groqq.env"))
load_dotenv(ENV_PATH)

# Currently supported Groq model (non-llama)
GROQ_MODEL = "qwen/qwen3-32b"

def get_groq_api_key() -> str:
    """
    Get the Groq API key from environment variables.
    """
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Please verify that the groqq.env file exists in the root directory and contains the key.")
    return api_key

def call_groq_api(system_prompt: str, user_prompt: str) -> str:
    """
    Send messages to the Groq API using the groq python client.
    Uses Qwen 3 32B — a fast, currently supported model on Groq.
    """
    import re
    api_key = get_groq_api_key()
    
    # Lazy import to handle missing SDK installations gracefully
    try:
        from groq import Groq
    except ImportError:
        raise ImportError("Groq Python SDK is not installed. Please run: pip install groq")
        
    try:
        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            model=GROQ_MODEL,
            temperature=0.2,
            max_tokens=4096,
        )
        content = chat_completion.choices[0].message.content
        
        # Strip <think>...</think> reasoning tags from models like Qwen
        content = re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        
        return content
    except Exception as e:
        raise RuntimeError(f"Groq API call failed (model: {GROQ_MODEL}): {str(e)}")

def parse_json_response(content: str) -> Any:
    """
    Clean and parse LLM output containing a JSON string.
    """
    # Attempt to locate JSON array structure if Markdown wrapping is present
    cleaned = content.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()
    
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback regex search for bracket boundaries if extra text exists
        import re
        match = re.search(r'\[\s*\{.*\}\s*\]', cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        raise ValueError(f"Failed to parse generation content as valid JSON array. Received: {content[:200]}...")

def generate_flashcards(vectorstore: FAISS, difficulty: str) -> List[Dict[str, str]]:
    """
    Retrieve context and generate flashcards.
    """
    # Retrieve relevant study context from the FAISS db
    # We query for broad overview topics to get a representative subset
    docs = retrieve_context(vectorstore, query="general key terms and definitions", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    
    sys_p = prompts.FLASHCARD_SYSTEM_PROMPT
    usr_p = prompts.FLASHCARD_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    
    output = call_groq_api(sys_p, usr_p)
    return parse_json_response(output)

def generate_mcqs(vectorstore: FAISS, difficulty: str) -> List[Dict[str, Any]]:
    """
    Retrieve context and generate Multiple Choice Questions (MCQs).
    """
    docs = retrieve_context(vectorstore, query="core concepts and facts", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    
    sys_p = prompts.MCQ_SYSTEM_PROMPT
    usr_p = prompts.MCQ_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    
    output = call_groq_api(sys_p, usr_p)
    return parse_json_response(output)

def generate_short_answers(vectorstore: FAISS, difficulty: str) -> List[Dict[str, str]]:
    """
    Retrieve context and generate Short Answer Questions.
    """
    docs = retrieve_context(vectorstore, query="detailed explanations and themes", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    
    sys_p = prompts.SHORT_ANSWER_SYSTEM_PROMPT
    usr_p = prompts.SHORT_ANSWER_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    
    output = call_groq_api(sys_p, usr_p)
    return parse_json_response(output)

def generate_summary(vectorstore: FAISS, difficulty: str) -> str:
    """
    Retrieve context and generate a complete study summary.
    """
    docs = retrieve_context(vectorstore, query="complete content summary, main topics, and terms", k=8)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    
    sys_p = prompts.SUMMARY_SYSTEM_PROMPT
    usr_p = prompts.SUMMARY_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    
    output = call_groq_api(sys_p, usr_p)
    return output
