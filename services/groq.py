"""Groq LLM calls (llama-3.3-70b by default)."""

from groq import Groq

from config import get_settings


class GroqNotConfigured(RuntimeError):
    pass


def _client() -> Groq:
    settings = get_settings()
    if not settings.groq_api_key:
        raise GroqNotConfigured("GROQ_API_KEY manquante dans .env")
    return Groq(api_key=settings.groq_api_key)


def chat(messages: list[dict], temperature: float = 0.3) -> str:
    """Send a chat completion and return the assistant text."""
    settings = get_settings()
    response = _client().chat.completions.create(
        model=settings.groq_model,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content or ""


def complete(prompt: str, temperature: float = 0.3) -> str:
    return chat([{"role": "user", "content": prompt}], temperature=temperature)
