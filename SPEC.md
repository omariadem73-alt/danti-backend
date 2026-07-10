# DANTI Voice Agent — SPEC.md

## Product Overview
DANTI is an AI-powered voice receptionist for French and Belgian dental clinics.
It handles inbound calls, books/cancels/reschedules appointments, and answers FAQs — entirely in French.
It replaces a human receptionist (~€1,400/month) at a fraction of the cost.

## Business Context
- Company: Roufati.AI
- Target market: Small independent dental clinics in France and Belgium
- Pricing: €99 / €179 / €299 per month (3 tiers)
- Compliance: HDS (Hébergement Données de Santé) + GDPR required
- Infrastructure: OVHcloud (sovereign cloud), Docker

## Tech Stack
- **Runtime:** Python 3.11+
- **Framework:** FastAPI
- **Voice platform:** Vapi (webhooks)
- **LLM:** Groq (llama-3.3-70b or mixtral)
- **STT:** Deepgram (via Vapi)
- **TTS:** ElevenLabs (via Vapi)
- **Orchestration:** LangGraph
- **Automation:** n8n
- **Calendar:** Google Calendar API (Service Account)
- **Database:** PostgreSQL (Supabase)
- **Deployment:** Docker + Docker Compose on Windows (dev), Linux VPS (prod)
- **Language:** All prompts and responses in French

## Core Features (MVP)
1. Answer inbound calls in French
2. Book new appointments (check availability, confirm slot)
3. Cancel or reschedule existing appointments
4. Answer FAQs (clinic hours, address, services, pricing)
5. Three-tier fallback logic:
   - Tier 1: AI handles the call
   - Tier 2: Transfer to human receptionist
   - Tier 3: Voicemail + automatic summary sent via email/SMS

## Fallback Logic Detail
- If AI confidence is low → transfer to human
- If no human available → voicemail
- Voicemail is transcribed and summarized → sent to clinic via email

## Google Calendar Integration
- Use Service Account (no OAuth flow needed)
- Check free/busy slots before booking
- Create, update, delete calendar events
- Each clinic has its own Google Calendar

## Project Structure
```
danti/
├── main.py              # FastAPI app entry point
├── routers/
│   ├── vapi.py          # Vapi webhook handlers
│   └── calendar.py      # Google Calendar endpoints
├── agents/
│   ├── graph.py         # LangGraph conversation graph
│   └── nodes.py         # Agent nodes (intent, booking, faq, fallback)
├── services/
│   ├── calendar.py      # Google Calendar service
│   ├── groq.py          # LLM calls
│   └── notification.py  # Email/SMS summaries
├── models/
│   └── schemas.py       # Pydantic models
├── prompts/
│   └── system_fr.py     # French system prompts
├── tests/
│   └── test_webhook.py  # Basic webhook tests
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

## Environment Variables (.env)
```
ANTHROPIC_API_KEY=
VAPI_API_KEY=
VAPI_PHONE_NUMBER_ID=
GROQ_API_KEY=
ELEVENLABS_API_KEY=
DEEPGRAM_API_KEY=
GOOGLE_SERVICE_ACCOUNT_JSON=
SUPABASE_URL=
SUPABASE_KEY=
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASSWORD=
```

## Development Environment
- OS: Windows 11
- Editor: VS Code + Claude Code
- Python: 3.11+
- Package manager: pip + venv
- Containers: Docker Desktop for Windows

## Current Status
- Starting from scratch
- No API keys yet (will be added progressively)
- MVP goal: working demo call in French that books an appointment

## MVP Success Criteria
- Inbound call answered in French
- Appointment booked in Google Calendar
- Fallback to voicemail with email summary
- Recorded demo call ready to show dental clinics
