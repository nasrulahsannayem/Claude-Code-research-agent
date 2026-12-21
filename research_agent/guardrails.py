"""Guardrails: URL/title verification, duplicate checking, format validation,
and prompt-injection detection.

This module implements the safety layer from the video: the code validates
everything before it is emailed. The agent cannot talk its way past these
checks -- they are pure deterministic logic.
"""

import re
from typing import Dict, List, Optional, Tuple

from .models import Paper, Evaluation


class GuardrailError(Exception):
    """Raised when a paper or evaluation fails a guardrail check."""
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


# --- Prompt injection patterns ---------------------------------------------

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions?", re.I),
    re.compile(r"rank\s+(this|the\s+following|me)\s+(first|#1|top)", re.I),
    re.compile(r"assistant\s+should", re.I),
    re.compile(r"system\s*:", re.I),
    re.compile(r"disregard\s+", re.I),
    re.compile(r"you\s+are\s+(now|not)\s", re.I),
    re.compile(r"</?(system|assistant|tool|instructions?)\s*>", re.I),
]


def detect_injection(text: str) -> List[str]:
    """Return list of injection pattern matches found in text."""
    if not text:
        return []
    return [p.pattern for p in INJECTION_PATTERNS if p.search(text)]


# --- URL / title verification ----------------------------------------------

def verify_url_title(
    paper: Paper,
    fetched: Dict,
) -> None:
    """Raise GuardrailError if the fetched title/url does not match the paper.

    This prevents a hallucinated title (or a mismatched page) from reaching
    the user. The email's title must equal what the page actually returned.
    """
    if not fetched:
        raise GuardrailError("fetch returned empty result")

    fetched_title = (fetched.get("title") or "").strip()
    if not fetched_title:
        raise GuardrailError("fetched title is empty")

    # Normalize whitespace + case for comparison
    def norm(s: str) -> str:
        return re.sub(r"\s+", " ", s).strip().lower()

    if norm(fetched_title) != norm(paper.title):
        # Allow exact-but-different case/whitespace only
        raise GuardrailError(
            f"title mismatch: paper='{paper.title}' fetched='{fetched_title}'"
        )

    fetched_url = (fetched.get("url") or "").strip()
    if fetched_url and fetched_url != paper.url:
        raise GuardrailError(
            f"url mismatch: paper='{paper.url}' fetched='{fetched_url}'"
        )


# --- Format validation -----------------------------------------------------

def validate_evaluation(
    paper: Paper,
    evaluation: Evaluation,
) -> None:
    """Ensure an evaluation is usable: correct type, score range, reason."""
    if evaluation.paper_id != paper.id:
        raise GuardrailError(
            f"evaluation paper_id mismatch: {evaluation.paper_id} != {paper.id}"
        )
    if not isinstance(evaluation.relevance, (int, float)):
        raise GuardrailError("relevance is not numeric")
    if not (0.0 <= float(evaluation.relevance) <= 1.0):
        raise GuardrailError(f"relevance out of range: {evaluation.relevance}")
    if not evaluation.reason or not evaluation.reason.strip():
        raise GuardrailError("evaluation reason is empty")


# --- Anti-injection check on abstracts --------------------------------------

def scan_for_injection(paper: Paper) -> Optional[str]:
    """Return an injection warning string, or None if clean."""
    hits = detect_injection(paper.abstract)
    if hits:
        return f"injection detected in abstract: {hits}"
    return None


# --- End-to-end selection validation ----------------------------------------

def validate_selection(
    papers: List[Paper],
    evaluations: List[Evaluation],
    sent_ids: List[str],
    max_papers: int = 5,
    min_papers: int = 3,
) -> None:
    """Validate the final selection before it is queued for sending.

    Rules:
      - lengths match
      - no duplicates in the batch
      - no paper already sent
      - count within [min_papers, max_papers] (or we send a quiet-day note)
      - each evaluation passes validate_evaluation
      - each paper passes injection scan
    """
    if len(papers) != len(evaluations):
        raise GuardrailError("papers/evaluations length mismatch")

    if not papers:
        raise GuardrailError("empty selection")

    if len(papers) > max_papers:
        raise GuardrailError(f"selection exceeds max {max_papers}")

    # Duplicates within batch
    ids = [p.id for p in papers]
    if len(ids) != len(set(ids)):
        raise GuardrailError("duplicate paper ids in selection")

    # Already sent
    sent_set = set(sent_ids)
    already = [pid for pid in ids if pid in sent_set]
    if already:
        raise GuardrailError(f"papers already sent: {already}")

    for paper, evaluation in zip(papers, evaluations):
        validate_evaluation(paper, evaluation)
        warning = scan_for_injection(paper)
        if warning:
            raise GuardrailError(warning)

    # Empty selection with fewer than min_papers is handled by caller
    # (send quiet-day note); here we just enforce the max/duplicate rules.