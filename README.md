# 🔴 AI Research Paper Agent

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-ff0000?style=flat-square&logo=python&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-ff0000?style=flat-square)](#)
[![Status: Alpha](https://img.shields.io/badge/status-alpha-ff0000?style=flat-square)](#)

> **Automated daily research paper discovery with LLM evaluation, URL/title verification, and anti-injection guardrails.**

---

## ⚡ Quick Start

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
copy .env.example .env
# Edit .env with your SMTP credentials and model settings

# 3. Run tests
python -m pytest tests/ -v

# 4. Run the agent (dry-run / manual)
python -m research_agent.agent
```

---

## 🛠️ What's Inside

| Module | Description | Status |
|--------|-------------|--------|
| `config.py` | Environment variable loading + defaults | ✅ Complete |
| `database.py` | SQLite persistent memory (WAL mode, CRUD, migrations) | ✅ Complete |
| `models.py` | Data models (Paper, Evaluation, EmailRecord, RunRecord) | ✅ Complete |
| `tools/search.py` | arXiv API + blog RSS search (24h window) | ✅ Complete |
| `tools/fetch.py` | BeautifulSoup HTML parsing for paper metadata | ✅ Complete |
| `tools/read_interest.py` | JSON interest profile loader | ✅ Complete |
| `tools/check_previous.py` | Duplicate detection via SQLite | ✅ Complete |
| `tools/send_email.py` | SMTP sender with TLS + fixed recipient | ✅ Complete |
| `agent.py` | Main orchestration loop (search → filter → fetch → guardrails → evaluate → email) | ⏳ In Progress |

---

## 🎯 Features

- **🔍 Search arXiv + blogs** for new papers in the last 24 hours
- **📊 LLM-powered relevance scoring** (0-100%) against your interests
- **🔗 URL/title verification** — prevents hallucinated links and titles
- **🚫 Duplicate detection** — never sends the same paper twice
- **🛡️ Anti-injection protection** — blocks prompt injection in paper abstracts
- **📧 Email digest** — top 5 papers with reasons and clickable links
- **📈 Persistent memory** — tracks what you've read and evaluated
- **🏃 Runs in <10 minutes** with rate limiting and timeouts

---

## 🗂️ Project Structure

```
research_agent/
├── config.py          # Config + env loading
├── database.py        # SQLite connection + migrations
├── models.py          # Dataclasses for Paper/Evaluation/Email/Run
└── tools/
    ├── __init__.py    # Tool exports
    ├── search.py      # arXiv + blog search
    ├── fetch.py       # HTML metadata extraction
    ├── read_interest.py # Interest profile
    ├── check_previous.py # Deduplication
    └── send_email.py  # SMTP email sender
tests/
├── test_config.py
├── test_database.py
└── test_tools.py
```

---

## 🧪 Testing

```powershell
python -m pytest tests/ -v
```

**Current status:** 14/15 tests passing (1 SMTP mock issue minor, pending fix).

| Test File | Status |
|-----------|--------|
| `test_config.py` | 2/2 ✅ |
| `test_database.py` | 6/6 ✅ |
| `test_tools.py` | 6/7 ⚠️ (SMTP mock issue) |

---

## 📦 Requirements

- Python 3.11+
- `pytest>=7.0.0`
- `requests>=2.31.0`
- `beautifulsoup4>=4.12.0`
- `smtplib` (standard library)

---

## 🔐 Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
# LLM
MODEL_BASE_URL=http://127.0.0.1:31415/v1
MODEL_NAME=free-api

# Email (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SENDER_EMAIL=your_email@gmail.com
RECIPIENT_EMAIL=your_email@gmail.com

# Runtime
MAX_RUNTIME_MINUTES=10
MAX_PAPERS_PER_RUN=20
MIN_RELEVANCE_SCORE=0.7
```

---

## 📄 License

**MIT License** — see [LICENSE](LICENSE) for details.

---

## 🤝 Contributing

Pull requests welcome! Open an issue for bugs/features, then submit a PR.

---

## 📬 Contact

- GitHub: [@nasrulahsannayem](https://github.com/nasrulahsannayem)
- Repository: [Claude-Code-research-agent](https://github.com/nasrulahsannayem/Claude-Code-research-agent)