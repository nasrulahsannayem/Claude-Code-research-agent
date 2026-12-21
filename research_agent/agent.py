"""Main research-agent orchestration loop.

Steps (per run):
  1. Search for new papers (arXiv + blogs)
  2. Read user interest profile
  3. Filter papers by interest keywords/weights
  4. Fetch each paper's page (source-of-truth metadata)
  5. Guardrails: verify URL/title, scan for injection, check duplicates
  6. Evaluate relevance with LLM (FreeLLMAPI)
  7. Select top papers (max 5, min 3 for normal email)
  8. Send email digest
  9. Log run results to persistent memory
"""

import re
import time
from datetime import datetime
from typing import List, Optional

from .config import Config
from .database import Database
from .models import Paper, Evaluation, RunRecord, EmailRecord
from .tools import search_papers, fetch_paper, read_interest, check_previous, send_email
from .guardrails import (
    verify_url_title,
    validate_evaluation,
    scan_for_injection,
    validate_selection,
    GuardrailError,
)


class AgentResult:
    """Outcome of a single agent run."""
    def __init__(
        self,
        success: bool,
        papers_found: int,
        papers_evaluated: int,
        papers_sent: int,
        error_message: Optional[str] = None,
        sent_papers: Optional[List[Paper]] = None,
    ):
        self.success = success
        self.papers_found = papers_found
        self.papers_evaluated = papers_evaluated
        self.papers_sent = papers_sent
        self.error_message = error_message
        self.sent_papers = sent_papers or []


def _score_relevance(
    paper: Paper,
    profile: dict,
) -> float:
    """Compute a naive relevance score from keyword matches (fallback).

    Used when LLM evaluation is unavailable or as a pre-filter before
    sending to the model. Returns 0.0-1.0.
    """
    keywords = profile.get("keywords", [])
    weights = profile.get("weights", {})
    text = f"{paper.title} {paper.abstract}".lower()
    if not keywords:
        return 0.5  # neutral when no profile set

    matches = sum(
        weights.get(kw.lower(), 1.0) for kw in keywords if kw.lower() in text
    )
    total = sum(max(1.0, v) for v in weights.values()) or 1.0
    return min(1.0, matches / total)


def _evaluate_with_llm(
    paper: Paper,
    profile: dict,
    config: Config,
) -> Evaluation:
    """Evaluate paper relevance using the FreeLLMAPI (OpenAI-compatible).

    Falls back to keyword scoring if the LLM is unreachable.
    """
    try:
        import requests

        prompt = (
            f"Title: {paper.title}\n"
            f"Authors: {', '.join(paper.authors)}\n"
            f"Abstract: {paper.abstract}\n"
            f"User interests: {profile}\n"
            "Rate relevance from 0.0 to 1.0 with a one-sentence reason. "
            "Reply with exactly: RELEVANCE: <score> | REASON: <text>"
        )

        resp = requests.post(
            f"{config.model_base_url}/chat/completions",
            json={
                "model": config.model_name,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
            },
            timeout=config.timeout_seconds,
        )
        resp.raise_for_status()
        data = resp.json()
        text = data["choices"][0]["message"]["content"]

        score = 0.5
        reason = text.strip()
        m = re.search(r"RELEVANCE:\s*([0-9]*\.?[0-9]+)", text)
        if m:
            score = max(0.0, min(1.0, float(m.group(1))))

        return Evaluation(
            paper_id=paper.id,
            relevance=score,
            reason=reason,
            keywords_matched=[],
        )

    except Exception:
        score = _score_relevance(paper, profile)
        return Evaluation(
            paper_id=paper.id,
            relevance=score,
            reason="Fallback keyword relevance score (LLM unavailable)",
            keywords_matched=[],
        )


def run_agent(config: Config, db: Database) -> AgentResult:
    """Execute the full research-agent loop. Returns AgentResult."""
    started_at = datetime.now()
    papers_found = 0
    papers_evaluated = 0

    try:
        # --- Step 1: Search -------------------------------------------------
        papers = search_papers(config, days=1)
        papers_found = len(papers)

        # --- Step 2: Interest profile --------------------------------------
        profile = read_interest(config)

        # --- Step 3-7: Filter → Fetch → Guardrails → Evaluate → Select ----
        candidates: List[Paper] = []
        evaluations: List[Evaluation] = []

        for paper in papers:
            # Skip duplicates
            if check_previous(db, paper):
                continue

            # Fetch page metadata (source of truth)
            try:
                fetched = fetch_paper(paper)
            except Exception as e:
                continue  # skip papers we cannot fetch

            # Guardrail: URL/title match
            try:
                verify_url_title(paper, fetched)
            except GuardrailError:
                continue  # skip mismatched/hallucinated entries

            # Guardrail: injection scan
            warning = scan_for_injection(paper)
            if warning:
                continue  # skip injected papers

            # Evaluate relevance
            eval_result = _evaluate_with_llm(paper, profile, config)
            validate_evaluation(paper, eval_result)

            candidates.append(paper)
            evaluations.append(eval_result)
            papers_evaluated += 1

            # Rate limiting
            time.sleep(config.request_delay)

        # Sort by relevance descending
        combined = sorted(
            zip(candidates, evaluations),
            key=lambda pe: pe[1].relevance,
            reverse=True,
        )
        candidates = [p for p, _ in combined]
        evaluations = [e for _, e in combined]

        # --- Step 8: Select and send ---------------------------------------
        sent_ids = db.get_sent_paper_ids()

        # Select top papers within [min_papers, max_papers]
        max_papers = config.max_papers_per_run
        if max_papers > 5:
            max_papers = 5  # hard cap per spec

        selected_papers = candidates[:max_papers]
        selected_evals = evaluations[:max_papers]

        email_sent = False
        if len(selected_papers) >= 3:
            # Full digest email
            validate_selection(selected_papers, selected_evals, sent_ids)
            email_sent = send_email(config, selected_papers, selected_evals, db)

            # Log sent papers
            from .models import EmailRecord
            from datetime import datetime as _dt
            for paper, evaluation in zip(selected_papers, selected_evals):
                record = EmailRecord(
                    paper_id=paper.id,
                    sent_at=_dt.now(),
                    recipient=config.recipient_email or "",
                    subject=f"Daily Research Papers - {len(selected_papers)} new finds",
                )
                db.log_email(record)

        elif len(selected_papers) > 0:
            # Quiet day note: fewer than 3 papers, log but don't email
            pass

        papers_sent = len(selected_papers) if email_sent else 0

        # --- Step 9: Log run ----------------------------------------------
        run = RunRecord(
            id=0,
            started_at=started_at,
            ended_at=datetime.now(),
            papers_found=papers_found,
            papers_evaluated=papers_evaluated,
            papers_sent=papers_sent,
            success=True,
            error_message=None,
        )
        db.log_run(run)

        return AgentResult(
            success=True,
            papers_found=papers_found,
            papers_evaluated=papers_evaluated,
            papers_sent=papers_sent,
            sent_papers=selected_papers if email_sent else [],
        )

    except Exception as exc:  # pragma: no cover - guard against crash loops
        run = RunRecord(
            id=0,
            started_at=started_at,
            ended_at=datetime.now(),
            papers_found=papers_found,
            papers_evaluated=papers_evaluated,
            papers_sent=0,
            success=False,
            error_message=str(exc),
        )
        db.log_run(run)
        return AgentResult(
            success=False,
            papers_found=papers_found,
            papers_evaluated=papers_evaluated,
            papers_sent=0,
            error_message=str(exc),
        )