"""Application settings loaded from environment / .env."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: str = ""
    vapi_api_key: str = ""
    vapi_phone_number_id: str = ""
    groq_api_key: str = ""
    elevenlabs_api_key: str = ""
    deepgram_api_key: str = ""
    google_service_account_json: str = ""  # path to the service-account JSON file
    supabase_url: str = ""
    supabase_key: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    groq_model: str = "llama-3.3-70b-versatile"
    clinic_timezone: str = "Europe/Paris"


@lru_cache
def get_settings() -> Settings:
    return Settings()
