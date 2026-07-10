"""Pydantic models for Vapi webhooks and appointment operations."""

from datetime import datetime

from pydantic import BaseModel, Field


# --- Vapi webhook payloads (https://docs.vapi.ai — server messages) --- #

class VapiFunctionCall(BaseModel):
    name: str
    parameters: dict = Field(default_factory=dict)


class VapiMessage(BaseModel):
    """Envelope Vapi posts to the server URL. Extra fields are kept loose on
    purpose: Vapi's payloads vary per message type."""

    type: str
    call: dict | None = None
    transcript: str | None = None
    summary: str | None = None
    functionCall: VapiFunctionCall | None = None
    toolCalls: list[dict] | None = None
    endedReason: str | None = None


class VapiWebhookPayload(BaseModel):
    message: VapiMessage


# --- Appointments --- #

class AvailabilityQuery(BaseModel):
    calendar_id: str
    day: datetime
    slot_minutes: int = 30


class AppointmentCreate(BaseModel):
    calendar_id: str
    patient_name: str
    patient_phone: str
    start_time: datetime
    duration_minutes: int = 30
    reason: str = ""


class AppointmentUpdate(BaseModel):
    calendar_id: str
    event_id: str
    new_start_time: datetime
    duration_minutes: int = 30


class Appointment(BaseModel):
    event_id: str
    start_time: datetime
    end_time: datetime
    patient_name: str
    status: str = "confirmed"
