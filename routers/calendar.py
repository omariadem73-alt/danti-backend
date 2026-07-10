"""REST endpoints for Google Calendar (used by n8n and for manual testing)."""

from fastapi import APIRouter, HTTPException

from models.schemas import AppointmentCreate, AppointmentUpdate, AvailabilityQuery
from services import calendar as calendar_service

router = APIRouter(prefix="/calendar", tags=["calendar"])


def _guard(func, *args, **kwargs):
    try:
        return func(*args, **kwargs)
    except calendar_service.CalendarNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/availability")
def availability(query: AvailabilityQuery):
    slots = _guard(
        calendar_service.get_free_slots, query.calendar_id, query.day, query.slot_minutes
    )
    return {"slots": [s.isoformat() for s in slots]}


@router.post("/appointments")
def create_appointment(body: AppointmentCreate):
    event = _guard(
        calendar_service.create_event,
        body.calendar_id,
        body.patient_name,
        body.patient_phone,
        body.start_time,
        body.duration_minutes,
        body.reason,
    )
    return {"event_id": event["id"], "status": "confirmed"}


@router.patch("/appointments")
def reschedule_appointment(body: AppointmentUpdate):
    event = _guard(
        calendar_service.update_event,
        body.calendar_id,
        body.event_id,
        body.new_start_time,
        body.duration_minutes,
    )
    return {"event_id": event["id"], "status": "rescheduled"}


@router.delete("/appointments/{calendar_id}/{event_id}")
def cancel_appointment(calendar_id: str, event_id: str):
    _guard(calendar_service.delete_event, calendar_id, event_id)
    return {"status": "cancelled"}
