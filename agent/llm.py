"""llm.py - the ONE place that talks to Groq.

Why a separate file? If you ever switch provider (Anthropic, OpenAI...), you only
change this file. The rest of the project does not care who the "brain" is.
"""
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # reads GROQ_API_KEY (and GROQ_MODEL) from the hidden .env file

# Model name comes from .env so you can change it without editing code.
# Current model names: https://console.groq.com/docs/models
MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")


def get_client() -> Groq:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError(
            "GROQ_API_KEY not found. Create a file named .env in the project root "
            "(copy .env.example) and paste your key from console.groq.com/keys."
        )
    return Groq(api_key=key)


def ask(prompt: str, system: str = "You are a helpful data analyst.") -> str:
    """Simple one-shot question -> answer. Used in Phase 2 (no tools yet)."""
    client = get_client()
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=1200,
    )
    return reply.choices[0].message.content
