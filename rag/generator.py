import json
from typing import List, Dict, Any, Optional
from langchain_community.vectorstores import FAISS
from rag.retriever import retrieve_context
import rag.prompts as prompts
from config.settings import get_api_key, GROQ_MODEL, validate_prompt_input

def call_groq_api(system_prompt: str, user_prompt: str, api_key: Optional[str] = None) -> str:
    """
    Send validated messages to the Groq API using the groq python client.
    The API key is loaded server-side and never exposed to clients.
    """
    import re
    api_key = api_key or get_api_key()
    validate_prompt_input(system_prompt)
    validate_prompt_input(user_prompt)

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

def generate_flashcards(vectorstore: FAISS, difficulty: str, api_key: Optional[str] = None) -> List[Dict[str, str]]:
    docs = retrieve_context(vectorstore, query="general key terms and definitions", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    sys_p = prompts.FLASHCARD_SYSTEM_PROMPT
    usr_p = prompts.FLASHCARD_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    output = call_groq_api(sys_p, usr_p, api_key=api_key)
    return parse_json_response(output)

def generate_mcqs(vectorstore: FAISS, difficulty: str, api_key: Optional[str] = None) -> List[Dict[str, Any]]:
    docs = retrieve_context(vectorstore, query="core concepts and facts", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    sys_p = prompts.MCQ_SYSTEM_PROMPT
    usr_p = prompts.MCQ_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    output = call_groq_api(sys_p, usr_p, api_key=api_key)
    return parse_json_response(output)

def generate_short_answers(vectorstore: FAISS, difficulty: str, api_key: Optional[str] = None) -> List[Dict[str, str]]:
    docs = retrieve_context(vectorstore, query="detailed explanations and themes", k=6)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    sys_p = prompts.SHORT_ANSWER_SYSTEM_PROMPT
    usr_p = prompts.SHORT_ANSWER_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    output = call_groq_api(sys_p, usr_p, api_key=api_key)
    return parse_json_response(output)

def generate_summary(vectorstore: FAISS, difficulty: str, api_key: Optional[str] = None) -> str:
    docs = retrieve_context(vectorstore, query="complete content summary, main topics, and terms", k=8)
    context_str = "\n\n".join([doc.page_content for doc in docs])
    sys_p = prompts.SUMMARY_SYSTEM_PROMPT
    usr_p = prompts.SUMMARY_USER_PROMPT.format(difficulty=difficulty, context=context_str)
    output = call_groq_api(sys_p, usr_p, api_key=api_key)
    return output
