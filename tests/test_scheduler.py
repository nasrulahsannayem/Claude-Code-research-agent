import json
import os
import tempfile
from unittest.mock import patch

from research_agent.config import Config
from research_agent.database import Database
from research_agent.scheduler import (
    run_claude_code_schedule,
    SCHEDULER_TASK_NAME,
)


def test_run_claude_code_schedule_writes_file():
    with tempfile.TemporaryDirectory() as tmp:
        # Monkeypatch cwd to temp dir
        with patch("research_agent.scheduler.os.getcwd", return_value=tmp):
            config = Config()
            from research_agent.database import Database
            db_path = os.path.join(tmp, "test.db")
            config.database_url = db_path
            db = Database(db_path)

            try:
                run_claude_code_schedule(config, db, interval_hours=24)
            finally:
                db.close()

            schedule_path = os.path.join(tmp, ".claude", "schedules", "research-agent-daily.json")
            assert os.path.exists(schedule_path)

            import json
            with open(schedule_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            assert data["name"] == "research-agent-daily"
            assert data["interval_hours"] == 24
            assert "SMTP_USERNAME" in data["secrets"]
            assert "SMTP_PASSWORD" in data["secrets"]
            assert "SENDER_EMAIL" in data["secrets"]
            assert "RECIPIENT_EMAIL" in data["secrets"]
            assert "network_access" in data
            assert len(data["network_access"]) > 0


def test_scheduler_task_name_constant():
    assert SCHEDULER_TASK_NAME == "ResearchAgentDailyRun"