import requests
from typing import Dict, Optional
from bs4 import BeautifulSoup

from ..models import Paper


def fetch_paper(paper: Paper) -> Dict:
    """Fetch detailed information from a paper's page.

    Returns a dict with title, authors, abstract, pdf_url, content.
    Makes the agent work from source, not memory.
    """
    try:
        response = requests.get(paper.url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract metadata from common formats (arXiv, blogs)
        title = _extract_title(soup, paper)
        authors = _extract_authors(soup, paper)
        abstract = _extract_abstract(soup, paper)
        pdf_url = _extract_pdf_url(soup, paper)

        # Get full content (optional, for LLM processing)
        content = response.text[:10000] if len(response.text) > 10000 else response.text

        return {
            "title": title,
            "authors": authors,
            "abstract": abstract,
            "pdf_url": pdf_url,
            "url": paper.url,
            "content": content,
            "source": paper.source
        }

    except requests.exceptions.RequestException as e:
        # Return error info rather than raising
        return {
            "title": paper.title,
            "authors": paper.authors,
            "abstract": paper.abstract,
            "pdf_url": paper.pdf_url,
            "url": paper.url,
            "content": "",
            "error": str(e),
            "source": paper.source
        }


def _extract_title(soup: BeautifulSoup, paper: Paper) -> str:
    """Extract title from HTML metadata or fallback to paper.title."""
    # Try meta tags first
    title_meta = soup.find("meta", attrs={"name": "citation_title"})
    if title_meta:
        return title_meta.get("content", paper.title)

    # Try og:title
    og_title = soup.find("meta", attrs={"property": "og:title"})
    if og_title:
        return og_title.get("content", paper.title)

    # Try h1 tag
    h1 = soup.find("h1")
    if h1:
        return h1.get_text(strip=True)

    # Fallback
    return paper.title


def _extract_authors(soup: BeautifulSoup, paper: Paper) -> list:
    """Extract authors from HTML metadata or fallback to paper.authors."""
    # Try meta tags
    authors_meta = soup.find_all("meta", attrs={"name": "citation_author"})
    if authors_meta:
        return [a.get("content", "") for a in authors_meta if a.get("content")]

    # Try og:title as fallback
    og_authors = soup.find("meta", attrs={"property": "og:author"})
    if og_authors:
        return [og_authors.get("content", paper.authors[0])] if paper.authors else []

    # Fallback
    return paper.authors


def _extract_abstract(soup: BeautifulSoup, paper: Paper) -> str:
    """Extract abstract from HTML metadata or fallback to paper.abstract."""
    # Try meta tags
    abstract_meta = soup.find("meta", attrs={"name": "description"})
    if abstract_meta:
        return abstract_meta.get("content", paper.abstract)

    # Try og:description
    og_desc = soup.find("meta", attrs={"property": "og:description"})
    if og_desc:
        return og_desc.get("content", paper.abstract)

    # Try citation_abstract
    citation_abstract = soup.find("meta", attrs={"name": "citation_abstract"})
    if citation_abstract:
        return citation_abstract.get("content", paper.abstract)

    # Fallback
    return paper.abstract


def _extract_pdf_url(soup: BeautifulSoup, paper: Paper) -> Optional[str]:
    """Extract PDF URL from HTML or fallback to paper.pdf_url."""
    # Try meta tags
    pdf_meta = soup.find("meta", attrs={"name": "citation_pdf_url"})
    if pdf_meta:
        return pdf_meta.get("content")

    # Try link rel="nofollow" type="application/pdf"
    pdf_link = soup.find("link", rel="nofollow", type="application/pdf")
    if pdf_link:
        return pdf_link.get("href")

    # Fallback
    return paper.pdf_url