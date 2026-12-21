from ..database import Database
from ..models import Paper


def check_previous(db: Database, paper: Paper) -> bool:
    """Check if a paper has been sent previously.

    Returns True if paper was already emailed, False if new.
    """
    # Check by paper ID
    sent_ids = db.get_sent_paper_ids()
    return paper.id in sent_ids