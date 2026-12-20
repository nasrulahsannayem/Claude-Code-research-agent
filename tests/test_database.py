import tempfile
import os
from datetime import datetime
from research_agent.database import Database
from research_agent.models import Paper, Evaluation, EmailRecord, RunRecord


def test_database_creates_tables():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        # Check tables exist
        papers = db.execute("SELECT name FROM sqlite_master WHERE type='table'")
        table_names = {row[0] for row in papers}
        assert {'papers', 'evaluations', 'emails_sent', 'runs'} <= table_names
        db.close()
    finally:
        os.unlink(db_path)


def test_insert_and_get_paper():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        paper = Paper(
            id="2301.12345",
            title="Test Paper",
            authors=["Author A", "Author B"],
            abstract="This is a test abstract.",
            url="https://arxiv.org/abs/2301.12345",
            published=datetime(2023, 1, 15, 10, 30),
            pdf_url="https://arxiv.org/pdf/2301.12345.pdf"
        )

        # Insert paper
        result = db.insert_paper(paper)
        assert result is True

        # Try to insert duplicate - should return False
        result2 = db.insert_paper(paper)
        assert result2 is False

        # Retrieve paper
        retrieved = db.get_paper(paper.id)
        assert retrieved is not None
        assert retrieved.id == paper.id
        assert retrieved.title == paper.title
        assert retrieved.authors == paper.authors
        assert retrieved.abstract == paper.abstract
        assert retrieved.url == paper.url
        assert retrieved.pdf_url == paper.pdf_url
        assert retrieved.published == paper.published
        assert retrieved.source == paper.source

        db.close()
    finally:
        if os.path.exists(db_path):
            try:
                os.unlink(db_path)
            except PermissionError:
                pass


def test_save_evaluation():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        # Insert paper first
        paper = Paper(
            id="2301.12345",
            title="Test Paper",
            authors=["Author A"],
            abstract="Test abstract",
            url="https://arxiv.org/abs/2301.12345",
            published=datetime(2023, 1, 15)
        )
        db.insert_paper(paper)

        evaluation = Evaluation(
            paper_id="2301.12345",
            relevance=0.85,
            reason="Highly relevant to AI agents",
            keywords_matched=["AI", "agent"]
        )

        row_id = db.save_evaluation(evaluation)
        assert row_id > 0

        # Check it was saved
        rows = db.execute("SELECT paper_id, relevance, reason, keywords_matched FROM evaluations WHERE id = ?", (row_id,))
        assert len(rows) == 1
        row = rows[0]
        assert row[0] == "2301.12345"
        assert row[1] == 0.85
        assert row[2] == "Highly relevant to AI agents"
        assert row[3] == "AI|agent"

        db.close()
    finally:
        os.unlink(db_path)


def test_get_sent_paper_ids():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        # Insert paper
        paper = Paper(
            id="2301.12345",
            title="Test Paper",
            authors=["Author A"],
            abstract="Test abstract",
            url="https://arxiv.org/abs/2301.12345",
            published=datetime(2023, 1, 15)
        )
        db.insert_paper(paper)

        # Log email
        email_record = EmailRecord(
            paper_id="2301.12345",
            sent_at=datetime(2023, 1, 16, 9, 0),
            recipient="test@example.com",
            subject="Test Subject"
        )
        db.log_email(email_record)

        # Check sent papers
        sent_ids = db.get_sent_paper_ids()
        assert "2301.12345" in sent_ids

        db.close()
    finally:
        os.unlink(db_path)


def test_log_run():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        run = RunRecord(
            id=0,
            started_at=datetime(2023, 1, 16, 8, 0),
            ended_at=datetime(2023, 1, 16, 8, 5),
            papers_found=10,
            papers_evaluated=5,
            papers_sent=3,
            success=True,
            error_message=None
        )

        row_id = db.log_run(run)
        assert row_id > 0

        rows = db.execute("SELECT papers_found, papers_evaluated, papers_sent, success FROM runs WHERE id = ?", (row_id,))
        assert len(rows) == 1
        row = rows[0]
        assert row[0] == 10
        assert row[1] == 5
        assert row[2] == 3
        assert row[3] == 1

        db.close()
    finally:
        os.unlink(db_path)


def test_get_new_papers():
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    try:
        db = Database(db_path)
        # Insert old paper
        old_paper = Paper(
            id="old-1",
            title="Old Paper",
            authors=["Author A"],
            abstract="Old abstract",
            url="https://arxiv.org/abs/old",
            published=datetime(2022, 1, 15)
        )
        db.insert_paper(old_paper)

        # Insert new paper
        new_paper = Paper(
            id="new-1",
            title="New Paper",
            authors=["Author B"],
            abstract="New abstract",
            url="https://arxiv.org/abs/new",
            published=datetime(2023, 1, 15)
        )
        db.insert_paper(new_paper)

        # Get papers since 2023-01-01
        since = datetime(2023, 1, 1)
        new_papers = db.get_new_papers(since, limit=100)
        assert len(new_papers) == 1
        assert new_papers[0].id == "new-1"
        assert new_papers[0].title == "New Paper"

        db.close()
    finally:
        os.unlink(db_path)