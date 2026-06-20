"""
LLM Service — wraps Groq API calls.
Model: llama-3.3-70b-versatile (free, fast, high-quality)
"""

import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

dotenv_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path)

# Available free Groq models (pick one)
DEFAULT_MODEL = "llama-3.3-70b-versatile"
FAST_MODEL    = "llama-3.1-8b-instant"   # faster / lighter tasks

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GROQ_API_KEY not set. Get a free key at https://console.groq.com"
            )
        _client = Groq(api_key=api_key)
    return _client


def chat(
    prompt: str,
    system: str = "You are a helpful AI assistant.",
    model: str = DEFAULT_MODEL,
    temperature: float = 0.7,
    max_tokens: int = 2048,
) -> str:
    """Send a chat completion request to Groq and return the text response."""
    client = get_client()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def fast_chat(prompt: str, system: str = "You are a helpful assistant.", **kwargs) -> str:
    """Use the lighter/faster model for simple tasks (hashtags, short rewrites, etc.)."""
    return chat(prompt, system=system, model=FAST_MODEL, **kwargs)
