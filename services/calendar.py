"""Google Calendar integration via Service Account (one calendar per clinic)."""

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from google.oauth2 import service_account
from googleapiclient.discovery import build

from config import get_settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]

OPENING_HOUR = 9
CLOSING_HOUR = 18


class CalendarNotConfigured(RuntimeError):
    pass


def _service():
    settings = get_settings()
    if not settings.google_service_account_json:
        raise CalendarNotConfigured("GOOGLE_SERVICE_ACCOUNT_JSON manquante dans .env")
    credentials = service_account.Credentials.from_service_account_file(
        settings.google_service_account_json, scopes=SCOPES
    )
    return build("calendar", "v3", credentials=credentials, cache_discovery=False)


def _tz() -> ZoneInfo:
    return ZoneInfo(get_settings().clinic_timezone)


def get_free_slots(calendar_id: str, day: datetime, slot_minutes: int = 30) -> list[datetime]:
    """Free slots for one day, within opening hours, via the freebusy API."""
    tz = _tz()
    day_start = datetime.combine(day.date(), time(OPENING_HOUR), tzinfo=tz)
    day_end = datetime.combine(day.date(), time(CLOSING_HOUR), tzinfo=tz)

    busy = _service().freebusy().query(body={
        "timeMin": day_start.isoformat(),
        "timeMax": day_end.isoformat(),
        "items": [{"id": calendar_id}],
    }).execute()["calendars"][calendar_id]["busy"]

    busy_ranges = [
        (datetime.fromisoformat(b["start"]), datetime.fromisoformat(b["end"]))
        for b in busy
    ]

    slots = []
    cursor = day_start
    step = timedelta(minutes=slot_minutes)
    while cursor + step <= day_end:
        if not any(start < cursor + step and end > cursor for start, end in busy_ranges):
            slots.append(cursor)
        cursor += step
    return slots


def create_event(
    calendar_id: str,
    patient_name: str,
    patient_phone: str,
    start_time: datetime,
    duration_minutes: int = 30,
    reason: str = "",
) -> dict:
    tz = _tz()
    if start_time.tzinfo is None:
        start_time = start_time.replace(tzinfo=tz)
    end_time = start_time + timedelta(minutes=duration_minutes)
    event = {
        "summary": f"RDV — {patient_name}",
        "description": f"Téléphone : {patient_phone}\nMotif : {reason or 'non précisé'}",
        "start": {"dateTime": start_time.isoformat()},
        "end": {"dateTime": end_time.isoformat()},
    }
    return _service().events().insert(calendarId=calendar_id, body=event).execute()


def update_event(
    calendar_id: str, event_id: str, new_start_time: datetime, duration_minutes: int = 30
) -> dict:
    tz = _tz()
    if new_start_time.tzinfo is None:
        new_start_time = new_start_time.replace(tzinfo=tz)
    end_time = new_start_time + timedelta(minutes=duration_minutes)
    return _service().events().patch(
        calendarId=calendar_id,
        eventId=event_id,
        body={
            "start": {"dateTime": new_start_time.isoformat()},
            "end": {"dateTime": end_time.isoformat()},
        },
    ).execute()


def delete_event(calendar_id: str, event_id: str) -> None:
    _service().events().delete(calendarId=calendar_id, eventId=event_id).execute()
