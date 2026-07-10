"""Vapi webhook handlers (server URL endpoints)."""

import logging
from datetime import datetime

from fastapi import APIRouter

from agents.graph import run_turn
from models.schemas import VapiWebhookPayload
from services import calendar as calendar_service
from services import groq
from services.notification import send_voicemail_summary
from prompts.system_fr import VOICEMAIL_SUMMARY_PROMPT
from config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/vapi", tags=["vapi"])


@router.post("/webhook")
async def vapi_webhook(payload: VapiWebhookPayload):
    message = payload.message
    logger.info("Vapi webhook: %s", message.type)

    if message.type == "function-call" and message.functionCall:
        return _handle_function_call(message.functionCall.name, message.functionCall.parameters)

    if message.type == "end-of-call-report":
        return _handle_end_of_call(message)

    if message.type in ("transcript", "conversation-update") and message.transcript:
        result = run_turn({"utterance": message.transcript})
        return {"reply": result.get("reply", ""), "action": result.get("action", "respond")}

    return {"status": "ignored", "type": message.type}


def _handle_function_call(name: str, params: dict) -> dict:
    """Booking tools the Vapi assistant can call mid-conversation."""
    try:
        if name == "check_availability":
            slots = calendar_service.get_free_slots(
                params["calendar_id"],
                datetime.fromisoformat(params["day"]),
                int(params.get("slot_minutes", 30)),
            )
            return {"result": [s.isoformat() for s in slots[:6]]}

        if name == "book_appointment":
            event = calendar_service.create_event(
                params["calendar_id"],
                params["patient_name"],
                params.get("patient_phone", ""),
                datetime.fromisoformat(params["start_time"]),
                int(params.get("duration_minutes", 30)),
                params.get("reason", ""),
            )
            return {"result": {"event_id": event["id"], "status": "confirmed"}}

        if name == "cancel_appointment":
            calendar_service.delete_event(params["calendar_id"], params["event_id"])
            return {"result": {"status": "cancelled"}}

        if name == "reschedule_appointment":
            event = calendar_service.update_event(
                params["calendar_id"],
                params["event_id"],
                datetime.fromisoformat(params["new_start_time"]),
                int(params.get("duration_minutes", 30)),
            )
            return {"result": {"event_id": event["id"], "status": "rescheduled"}}

        return {"error": f"Fonction inconnue : {name}"}

    except calendar_service.CalendarNotConfigured as exc:
        logger.warning("Agenda non configuré : %s", exc)
        return {"error": "Agenda non configuré, transfert vers la réception."}
    except (KeyError, ValueError) as exc:
        logger.warning("Paramètres invalides pour %s : %s", name, exc)
        return {"error": "Paramètres invalides."}


def _handle_end_of_call(message) -> dict:
    """Tier 3: summarize the call/voicemail and email it to the clinic."""
    transcript = message.transcript or ""
    summary = message.summary or ""
    if not summary and transcript:
        try:
            summary = groq.complete(VOICEMAIL_SUMMARY_PROMPT.format(transcript=transcript))
        except groq.GroqNotConfigured:
            summary = transcript[:500]

    caller = ""
    if message.call:
        caller = (message.call.get("customer") or {}).get("number", "")

    clinic_email = get_settings().smtp_user  # MVP: clinic inbox = sender inbox
    sent = send_voicemail_summary(clinic_email, caller, summary) if summary else False
    return {"status": "processed", "summary_sent": sent}
