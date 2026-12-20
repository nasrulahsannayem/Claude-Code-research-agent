import os
import tempfile
from research_agent.config import Config


def test_config_loads():
    config = Config()
    assert config.model_base_url == "http://127.0.0.1:31415/v1"
    assert config.model_name == "free-api"
    assert config.max_runtime_minutes == 10
    assert config.max_papers_per_run == 20
    assert config.min_relevance_score == 0.7
    assert config.interest_file == "interests.json"
    assert config.database_url == "research_agent.db"
    assert config.smtp_server == "smtp.gmail.com"
    assert config.smtp_port == 587
    assert config.request_delay == 1.0
    assert config.timeout_seconds == 30


def test_config_env_override():
    # Temporarily set environment variables
    old_env = dict(os.environ)
    try:
        os.environ["MODEL_BASE_URL"] = "http://custom.example.com/v1"
        os.environ["MAX_RUNTIME_MINUTES"] = "15"
        os.environ["INTEREST_FILE"] = "custom_interests.json"

        config = Config()
        assert config.model_base_url == "http://custom.example.com/v1"
        assert config.max_runtime_minutes == 15
        assert config.interest_file == "custom_interests.json"
    finally:
        os.environ.clear()
        os.environ.update(old_env)