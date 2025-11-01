"""
Configuration management for Finance Manager AI
"""
from pydantic_settings import BaseSettings
from typing import Literal
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # AI Provider
    llm_provider: Literal["gemini", "grok"] = "gemini"
    gemini_api_key: str
    grok_api_key: str = ""

    # Google Sheets
    google_sheets_spreadsheet_id: str
    google_application_credentials: str
    google_oauth_credentials: str

    # MongoDB
    mongodb_uri: str
    mongodb_database: str = "finance_manager"
    mongodb_sessions_collection: str = "sessions"
    mongodb_conversations_collection: str = "conversations"

    # Application
    app_name: str = "Finance Manager AI"
    app_version: str = "1.0.0"
    debug: bool = True
    allowed_origins: str = "http://localhost:3000,http://localhost:8080"

    # Security
    secret_key: str
    session_timeout_minutes: int = 60

    # User Preferences
    default_currency: str = "INR"
    default_timezone: str = "Asia/Kolkata"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
