"""DANTI Voice Agent — FastAPI entry point.

Réceptionniste vocale IA pour cabinets dentaires (France & Belgique).
"""

import logging

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()
logging.basicConfig(level=logging.INFO)

from routers import calendar, vapi  # noqa: E402 — settings need .env loaded first

app = FastAPI(
    title="DANTI Voice Agent",
    description="Réceptionniste vocale IA pour cabinets dentaires (France & Belgique)",
    version="0.2.0",
)

app.include_router(vapi.router)
app.include_router(calendar.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "DANTI"}


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "danti-voice-agent"}
