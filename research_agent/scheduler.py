"""Scheduler: Windows Task Scheduler + Claude Code scheduled task wrapper.

The research agent runs daily via a scheduler. On Windows this uses schtasks.exe
via subprocess; in Claude Code it maps to `/slash schedule` so runs continue
even when your laptop is closed.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from typing import List, Optional

from .config import Config
from .agent import run_agent
from .database import Database


SCHEDULER_TASK_NAME = "ResearchAgentDailyRun"


def build_agent_command() -> List[str]:
    """Return the command to run the agent once (one-shot mode)."""
    python_exe = sys.executable
    # Run as a module so imports work correctly
    return [python_exe, "-m", "research_agent.scheduler", "--run-once"]


def create_windows_scheduled_task(
    config: Config,
    hour: int = 8,
    minute: int = 0,
) -> bool:
    """Register a Windows Task Scheduler task to run the agent daily.

    Returns True if registered successfully.
    """
    cmd = build_agent_command()
    cmd_str = " ".join(f'"{c}"' for c in cmd)

    # daily trigger at the given time
    start_boundary = datetime.now().replace(
        hour=hour, minute=minute, second=0, microsecond=0
    ).isoformat()

    try:
        subprocess.run(
            [
                "schtasks", "/Create",
                "/TN", SCHEDULER_TASK_NAME,
                "/TR", cmd_str,
                "/SC", "DAILY",
                "/ST", f"{hour:02d}:{minute:02d}",
                "/SD", start_boundary[:10],
                "/F",  # force overwrite if exists
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return True
    except subprocess.CalledProcessError as exc:
        print(f"Failed to create scheduled task: {exc.stderr}")
        return False


def delete_windows_scheduled_task() -> bool:
    """Remove the Windows Task Scheduler task if it exists."""
    try:
        subprocess.run(
            ["schtasks", "/Delete", "/TN", SCHEDULER_TASK_NAME, "/F"],
            check=True,
            capture_output=True,
            text=True,
        )
        return True
    except subprocess.CalledProcessError:
        return False  # may not exist


def run_claude_code_schedule(
    config: Config,
    db: Database,
    interval_hours: int = 24,
) -> None:
    """Register a Claude Code scheduled task (/slash schedule equivalent).

    Claude Code scheduled tasks run in the cloud, so they continue even when
    your laptop is closed. This writes a schedule definition file that Claude
    Code can import via /slash schedule.

    Note: Actual /slash schedule registration happens via Claude Code CLI.
    This function writes the prompt/config needed.
    """
    prompt = (
        "Run the research agent once: `python -m research_agent.agent`. "
        "Search new papers, evaluate against interests, verify URLs/titles, "
        "send email digest of top papers, and log results. "
        "This task must be self-contained: no human monitoring required."
    )

    schedule_def = {
        "name": "research-agent-daily",
        "prompt": prompt,
        "interval_hours": interval_hours,
        "repository": os.getcwd(),
        "network_access": [
            "arxiv.org",
            "export.arxiv.org",
            config.model_base_url.replace("http://", "").replace("https://", ""),
        ],
        "secrets": ["SMTP_USERNAME", "SMTP_PASSWORD", "SENDER_EMAIL", "RECIPIENT_EMAIL"],
    }

    schedule_path = os.path.join(os.getcwd(), ".claude", "schedules", "research-agent-daily.json")
    os.makedirs(os.path.dirname(schedule_path), exist_ok=True)
    with open(schedule_path, "w", encoding="utf-8") as f:
        json.dump(schedule_def, f, indent=2)

    print(f"Schedule definition written to {schedule_path}")
    print("Register it in Claude Code via: /slash schedule research-agent-daily")


def run_agent_once(config: Config, db: Database):
    """Single execution entry point (called by scheduler)."""
    result = run_agent(config, db)

    print(f"Research Agent Run Summary:")
    print(f"  Papers found:  {result.papers_found}")
    print(f"  Evaluated:     {result.papers_evaluated}")
    print(f"  Sent via email: {result.papers_sent}")
    if result.error_message:
        print(f"  Error: {result.error_message}")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Research Agent Scheduler")
    parser.add_argument("--run-once", action="store_true", help="Run agent once and exit")
    args = parser.parse_args()

    if args.run_once:
        config = Config()
        db = Database(config.database_url)
        try:
            run_agent_once(config, db)
        finally:
            db.close()