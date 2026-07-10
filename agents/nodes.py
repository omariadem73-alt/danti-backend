"""LangGraph nodes: intent classification, booking, FAQ, and fallback."""

import logging
from typing import TypedDict

from prompts.system_fr import (
    FALLBACK_TRANSFER_MESSAGE,
    FALLBACK_VOICEMAIL_MESSAGE,
    INTENT_CLASSIFIER_PROMPT,
    RECEPTIONIST_SYSTEM_PROMPT,
)
from services import groq

logger = logging.getLogger(__name__)

VALID_INTENTS = {"book", "cancel", "reschedule", "faq", "human", "unknown"}


class CallState(TypedDict, total=False):
    utterance: str          # what the caller just said
    clinic_name: str
    clinic_context: str     # hours, address, services, pricing (free text)
    human_available: bool   # Tier 2 available?
    intent: str
    reply: str              # what the agent should say back
    action: str             # respond | transfer | voicemail


def classify_intent(state: CallState) -> CallState:
    """Tier 1 entry: classify the caller's intent with Groq."""
    try:
        raw = groq.complete(
            INTENT_CLASSIFIER_PROMPT.format(utterance=state.get("utterance", "")),
            temperature=0.0,
        )
        intent = raw.strip().lower().split()[0] if raw.strip() else "unknown"
    except groq.GroqNotConfigured:
        logger.warning("Groq non configuré — bascule vers le fallback humain")
        intent = "human"
    if intent not in VALID_INTENTS:
        intent = "unknown"
    return {**state, "intent": intent}


def _converse(state: CallState) -> str:
    system = RECEPTIONIST_SYSTEM_PROMPT.format(
        clinic_name=state.get("clinic_name", "du cabinet"),
        clinic_context=state.get("clinic_context", "non renseignées"),
    )
    return groq.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": state.get("utterance", "")},
    ])


def handle_booking(state: CallState) -> CallState:
    """Book / cancel / reschedule conversations (slot lookup happens through
    the Vapi function-call endpoint; here the LLM drives the dialogue)."""
    try:
        return {**state, "reply": _converse(state), "action": "respond"}
    except groq.GroqNotConfigured:
        return fallback(state)


def handle_faq(state: CallState) -> CallState:
    try:
        return {**state, "reply": _converse(state), "action": "respond"}
    except groq.GroqNotConfigured:
        return fallback(state)


def fallback(state: CallState) -> CallState:
    """Tier 2: transfer to a human; Tier 3: voicemail when nobody is free."""
    if state.get("human_available", True):
        return {**state, "reply": FALLBACK_TRANSFER_MESSAGE, "action": "transfer"}
    return {**state, "reply": FALLBACK_VOICEMAIL_MESSAGE, "action": "voicemail"}
