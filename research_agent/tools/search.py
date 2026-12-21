import time
import requests
from typing import List, Optional
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

from ..config import Config
from ..models import Paper


def search_papers(config: Config, days: int = 1) -> List[Paper]:
    """Search for new papers from arXiv and blogs published in the last N days.

    Returns list of Paper objects. Handles rate limits and errors gracefully.
    """
    since = datetime.now() - timedelta(days=days)
    papers = []

    # Search arXiv
    try:
        arxiv_papers = _search_arxiv(since, days)
        papers.extend(arxiv_papers)
    except Exception as e:
        print(f"arXiv search failed: {e}")

    # Search blogs (if configured)
    try:
        blog_papers = _search_blogs(since, days, config)
        papers.extend(blog_papers)
    except Exception as e:
        print(f"Blog search failed: {e}")

    # Rate limiting: ensure we don't exceed request_delay between calls
    time.sleep(config.request_delay)

    return papers


def _search_arxiv(since: datetime, days: int) -> List[Paper]:
    """Search arXiv API for papers published in the last N days."""
    # arXiv API query: all:field with date range
    # Format: submittedDate:[YYYYMMDDHHMM TO YYYYMMDDHHMM]
    start_date = since.strftime("%Y%m%d%H%M")
    end_date = datetime.now().strftime("%Y%m%d%H%M")

    url = "http://export.arxiv.org/api/query"
    params = {
        "search_query": f"submittedDate:[{start_date} TO {end_date}]",
        "max_results": 50,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    return _parse_arxiv_xml(response.text)


def _parse_arxiv_xml(xml_text: str) -> List[Paper]:
    """Parse arXiv API XML response into Paper objects."""
    papers = []
    ns = {"atom": "http://www.w3.org/2005/Atom"}

    root = ET.fromstring(xml_text)

    for entry in root.findall("atom:entry", ns):
        paper_id = entry.find("atom:id", ns).text.split("/")[-1]  # Extract arXiv ID
        title = entry.find("atom:title", ns).text.strip()
        authors = []
        for author in entry.findall("atom:author", ns):
            name = author.find("atom:name", ns).text
            authors.append(name)
        abstract = entry.find("atom:summary", ns).text.strip()

        # Get published date
        published_str = entry.find("atom:published", ns).text
        published = datetime.fromisoformat(published_str.replace("Z", "+00:00"))

        # Get PDF URL
        pdf_url = None
        for link in entry.findall("atom:link", ns):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")
                break

        # Get URL (abs page)
        url = f"https://arxiv.org/abs/{paper_id}"

        papers.append(Paper(
            id=paper_id,
            title=title,
            authors=authors,
            abstract=abstract,
            url=url,
            published=published,
            pdf_url=pdf_url,
            source="arxiv"
        ))

    return papers


def _search_blogs(since: datetime, days: int, config: Config) -> List[Paper]:
    """Search blog RSS feeds for new posts in the last N days.

    Blog URLs should be configured in config.blog_feeds.
    """
    # Placeholder - implement when blog feeds are configured
    # For now, return empty list to avoid errors
    return []