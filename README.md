<svg width="28" height="28" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 7l-5 5h10z" fill="white"/>
</svg> AI Research Paper Agent

[![Python](https://img.shields.io/badge/Python-3.11%2B-e53935?style=flat-square&logo=python&logoColor=ffffff)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-e53935?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Alpha-e53935?style=flat-square)](#)

> **Automated daily research paper discovery with LLM evaluation, URL/title verification, and anti-injection guardrails.**

> **আস্তানা:** [বাংলা ভার্সন / Bangla version](README.bn.md)

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M5 3h14l-7 14z" fill="white"/>
</svg> Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment (SMTP + LLM settings)
cp .env.example .env
# Edit .env with your SMTP credentials and model base URL

# 3. Run the test suite
python -m pytest tests/ -v

# 4. Run the agent (manual / dry-run)
python -m research_agent.agent
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-1 16H6v-4h12zm0-5H6V9h12z" fill="white"/>
</svg> What's Inside

| Module | Description | Status |
|--------|-------------|--------|
| `config.py` | Environment variable loading + defaults | Complete |
| `database.py` | SQLite persistent memory (WAL mode, CRUD, migrations) | Complete |
| `models.py` | Data models (Paper, Evaluation, EmailRecord, RunRecord) | Complete |
| `tools/search.py` | arXiv API + blog RSS search (24-hour window) | Complete |
| `tools/fetch.py` | BeautifulSoup HTML metadata extraction | Complete |
| `tools/read_interest.py` | JSON interest profile loader | Complete |
| `tools/check_previous.py` | Duplicate detection via SQLite | Complete |
| `tools/send_email.py` | SMTP sender with TLS + fixed recipient | Complete |
| `agent.py` | Main orchestration loop (search → filter → fetch → guardrails → evaluate → email) | In Progress |

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 2l-4 4h3v5h-2v4h2v5h-3l4 4 4-4h-3v-5h2v-4h-2V7h3z" fill="white"/>
</svg> Features

- **Search arXiv + blogs** for new papers published in the last 24 hours
- **LLM-powered relevance scoring** (0-100%) against your interest profile
- **URL/title verification** — blocks hallucinated links and mismatched titles
- **Duplicate detection** — never sends the same paper twice
- **Anti-injection protection** — rejects prompt injection in paper abstracts
- **Email digest** — top 5 papers with reasons and clickable links
- **Persistent memory** — tracks what you've read and evaluated (SQLite)
- **Runs under 10 minutes** with rate limiting and timeouts
- **Small, testable codebase** — 14/15 unit tests passing

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M4 14h4v-4H4v4zm0 5h4v-4H4v4zm0-3h4v-9H4v9zm5-9v8h4V5h-4z" fill="white"/>
</svg> Project Structure

```
research_agent/
├── config.py             # Configuration + environment loading
├── database.py           # SQLite connection + migrations
├── models.py             # Dataclasses (Paper/Evaluation/Email/Run)
└── tools/
    ├── __init__.py       # Tool exports
    ├── search.py         # arXiv + blog search
    ├── fetch.py          # HTML metadata extraction
    ├── read_interest.py  # Interest profile loader
    ├── check_previous.py # Deduplication
    └── send_email.py     # SMTP email sender
tests/
├── test_config.py        # 2/2 passing
├── test_database.py      # 6/6 passing
└── test_tools.py         # 6/7 passing (SMTP mock issue pending)
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z" fill="white"/>
</svg> Testing

```bash
python -m pytest tests/ -v
```

| Test File | Result |
|-----------|--------|
| `test_config.py` | 2/2 passing |
| `test_database.py` | 6/6 passing |
| `test_tools.py` | 6/7 passing (one SMTP mock issue, pending fix) |

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M19 2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 16H5V4h14v14zm-7-4c0 .55-.45 1-1 1s-1-.45-1-1V7c0-.55.45-1 1-1s1 .45 1 1z" fill="white"/>
</svg> Requirements

- Python 3.11+
- `pytest>=7.0.0`
- `requests>=2.31.0`
- `beautifulsoup4>=4.12.0`
- `smtplib` (Python standard library)

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M11 17q0 6 0 12l7-12-7-12zM12 0Q8 0 7 1.2t-2 3.2t-.5 4.5t0 5 0.5 4.5t2 3.2t1 1.2t5 0t1-1.2t2-3.2t0.5-4.5t0-5t-0.5-4.5T16 4.4T14 1.2T12 0zm-1 20q0-.9-.9-1.8t-2.2-1.8t-2.7 0t-2.2 1.8t-.9 1.8q0 2.25 1.8 3.6t3.6 0t3.6-3.6t-1.8-3.6zM12 6.4q-.45 0-.75-.3t-.3-.75t0-.75.3-.75.75-.3t.75.3t.3.75t0 .75-.3.75-.75.3z" fill="white"/>
</svg> Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
# LLM configuration
MODEL_BASE_URL=http://127.0.0.1:31415/v1
MODEL_NAME=free-api
API_KEY=your-free-llm-api-key-or-blank

# Email configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SENDER_EMAIL=your_email@gmail.com
RECIPIENT_EMAIL=your_email@gmail.com

# Runtime limits
MAX_RUNTIME_MINUTES=10
MAX_PAPERS_PER_RUN=20
MIN_RELEVANCE_SCORE=0.7
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5zm-3 6l-2-3v3l2 3zm4-3l2 3v-3l-2-3zm3 6.18L13 16l-3 1v-4l3 1z" fill="white"/>
</svg> License

**MIT License** — see [LICENSE](LICENSE) for details.

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M13 2h-6l-2 2V4H2v16h20V4h-2v2l-2-2h-6zm-2 16l-4-4h12l-4 4zm4-16h-8l-1 1h10l-1-1z" fill="white"/>
</svg> Contributing

Pull requests are welcome. Open an issue for bugs or feature requests, then submit a PR.

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z" fill="white"/>
</svg> Contact

- GitHub: [@nasrulahsannayem](https://github.com/nasrulahsannayem)
- Repository: [Claude-Code-research-agent](https://github.com/nasrulahsannayem/Claude-Code-research-agent)

---

<p align="center">
  <svg width="200" height="4" viewBox="0 0 200 4" xmlns="http://www.w3.org/2000/svg">
    <rect width="50%" height="4" fill="#e53935" rx="2"/>
    <rect x="50%" width="50%" height="4" fill="#e53935" rx="2" opacity="0.3"/>
  </svg>
</p>

<p align="center" style="color: #888;">
  Built with <svg width="16" height="16" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
    <circle cx="12" cy="12" r="10" fill="#e53935"/>
    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-4-4h8l-4 4zm0-5l-4-4h8l-4 4z" fill="white"/>
  </svg> Claude Code
</p>