import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    # Model settings
    model_base_url: str = "http://127.0.0.1:31415/v1"
    model_name: str = "free-api"
    api_key: Optional[str] = None

    # Runtime limits
    max_runtime_minutes: int = 10
    max_papers_per_run: int = 20
    min_relevance_score: float = 0.7

    # File paths
    interest_file: str = "interests.json"
    database_url: str = "research_agent.db"

    # Email settings
    smtp_server: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_username: Optional[str] = os.getenv("SMTP_USERNAME")
    smtp_password: Optional[str] = os.getenv("SMTP_PASSWORD")
    sender_email: Optional[str] = os.getenv("SENDER_EMAIL")
    recipient_email: Optional[str] = os.getenv("RECIPIENT_EMAIL")

    # Rate limiting
    request_delay: float = 1.0  # seconds between API calls
    timeout_seconds: int = 30

    def __post_init__(self):
        # Load from environment variables if set
        if os.getenv("MODEL_BASE_URL"):
            self.model_base_url = os.getenv("MODEL_BASE_URL")
        if os.getenv("MODEL_NAME"):
            self.model_name = os.getenv("MODEL_NAME")
        if os.getenv("MAX_RUNTIME_MINUTES"):
            self.max_runtime_minutes = int(os.getenv("MAX_RUNTIME_MINUTES"))
        if os.getenv("INTEREST_FILE"):
            self.interest_file = os.getenv("INTEREST_FILE")
        if os.getenv("DATABASE_URL"):
            self.database_url = os.getenv("DATABASE_URL")