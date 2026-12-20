from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class Paper:
    id: str  # arXiv ID or URL hash
    title: str
    authors: List[str]
    abstract: str
    url: str
    published: datetime
    pdf_url: Optional[str] = None
    source: str = "arxiv"  # arxiv, blog, etc.


@dataclass
class Evaluation:
    paper_id: str
    relevance: float  # 0.0 to 1.0
    reason: str  # one-sentence explanation
    keywords_matched: List[str]


@dataclass
class EmailRecord:
    paper_id: str
    sent_at: datetime
    recipient: str
    subject: str
    message_id: Optional[str] = None


@dataclass
class RunRecord:
    id: int
    started_at: datetime
    ended_at: Optional[datetime]
    papers_found: int
    papers_evaluated: int
    papers_sent: int
    success: bool
    error_message: Optional[str] = None