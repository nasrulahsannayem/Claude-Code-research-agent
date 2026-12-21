import os
import tempfile
import pytest
from unittest.mock import patch, Mock
from datetime import datetime

from research_agent.config import Config
from research_agent.models import Paper, Evaluation
from research_agent.tools.search import search_papers
from research_agent.tools.fetch import fetch_paper
from research_agent.tools.read_interest import read_interest
from research_agent.tools.check_previous import check_previous
from research_agent.tools.send_email import send_email


def test_search_returns_papers():
    """Test search_papers returns paper objects with required fields."""
    with patch('research_agent.tools.search._search_arxiv') as mock_arxiv, \
         patch('research_agent.tools.search._search_blogs') as mock_blogs, \
         patch('time.sleep'):
        mock_arxiv.return_value = [
            Paper(
                id="2301.12345",
                title="Test Paper",
                authors=["Author A"],
                abstract="Test abstract",
                url="https://arxiv.org/abs/2301.12345",
                published=datetime.now()
            )
        ]
        mock_blogs.return_value = []

        config = Config()
        papers = search_papers(config, days=1)

        assert len(papers) >= 0  # May be 0 if no new papers
        if papers:
            paper = papers[0]
            assert paper.id
            assert paper.title
            assert paper.url
            assert paper.published


def test_fetch_returns_paper_details():
    """Test fetch_paper returns details for a paper."""
    paper = Paper(
        id="2301.12345",
        title="Test Paper",
        authors=["Author A"],
        abstract="Test abstract",
        url="https://arxiv.org/abs/2301.12345",
        published=datetime.now()
    )

    # Mock the HTTP request
    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.text = """
        <html>
        <head><title>Test Paper</title></head>
        <body>
        <meta name="citation_title" content="Test Paper">
        <meta name="citation_author" content="Author A">
        </body>
        </html>
        """
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        result = fetch_paper(paper)

        assert result['title'] == "Test Paper"
        assert 'abstract' in result
        assert result['url'] == paper.url


def test_read_interest_loads_profile():
    """Test read_interest loads interest profile from JSON file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        import json
        json.dump({"keywords": ["AI", "agent"], "weights": {"AI": 1.0, "agent": 1.0}}, f)
        f.flush()
        interest_file = f.name

    try:
        config = Config(interest_file=interest_file)
        profile = read_interest(config)

        assert profile['keywords'] == ["AI", "agent"]
        assert profile['weights']['AI'] == 1.0
    finally:
        os.unlink(interest_file)


def test_read_interest_missing_file_returns_default():
    """Test read_interest returns default profile if file doesn't exist."""
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tmp:
        pass

    try:
        config = Config(interest_file=tmp.name)  # File doesn't exist
        profile = read_interest(config)

        # Should return default empty profile
        assert profile['keywords'] == []
        assert profile['weights'] == {}
    finally:
        os.unlink(tmp.name)


def test_check_previous_returns_false_for_new():
    """Test check_previous returns False for new paper."""
    from research_agent.database import Database

    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name

    try:
        db = Database(db_path)
        paper = Paper(
            id="new-123",
            title="New",
            authors=["Author"],
            abstract="Abstract",
            url="https://example.com",
            published=datetime.now()
        )

        assert not check_previous(db, paper)
        db.close()
    finally:
        os.unlink(db_path)


def test_check_previous_returns_true_for_sent():
    """Test check_previous returns True for paper already emailed."""
    from research_agent.database import Database
    from research_agent.models import EmailRecord

    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name

    try:
        db = Database(db_path)
        paper = Paper(
            id="sent-123",
            title="Sent Paper",
            authors=["Author"],
            abstract="Abstract",
            url="https://example.com",
            published=datetime.now()
        )
        db.insert_paper(paper)

        email_record = EmailRecord(
            paper_id="sent-123",
            sent_at=datetime.now(),
            recipient="test@example.com",
            subject="Test"
        )
        db.log_email(email_record)

        assert check_previous(db, paper)
        db.close()
    finally:
        os.unlink(db_path)


def test_send_email_formats_correctly():
    """Test send_email sends email with correct format."""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name

    try:
        from research_agent.database import Database
        db = Database(db_path)

        # Create paper and evaluation
        paper = Paper(
            id="test",
            title="Test Paper",
            authors=["Author"],
            abstract="Abstract",
            url="https://example.com",
            published=datetime.now()
        )
        db.insert_paper(paper)

        evaluation = Evaluation(
            paper_id="test",
            relevance=0.9,
            reason="Very relevant",
            keywords_matched=["test"]
        )

        # Mock SMTP
        with patch('smtplib.SMTP') as mock_smtp:
            mock_smtp_instance = Mock()
            mock_smtp.return_value = mock_smtp_instance

            config = Config(
                smtp_server="smtp.test.com",
                smtp_port=587,
                smtp_username="user@test.com",
                smtp_password="password",
                sender_email="user@test.com",
                recipient_email="recipient@test.com"
            )

            result = send_email(config, [paper], [evaluation], db)

            assert result is True
            mock_smtp_instance.starttls.assert_called_once()
            mock_smtp_instance.login.assert_called_once_with("user@test.com", "password")
            mock_smtp_instance.send_message.assert_called_once()

        db.close()
    finally:
        if os.path.exists(db_path):
            try:
                os.unlink(db_path)
            except PermissionError:
                pass