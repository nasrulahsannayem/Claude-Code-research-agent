<svg width="28" height="28" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 7l-5 5h10z" fill="white"/>
</svg> AI গবেষণা পেপার এজেন্ট

[![Python](https://img.shields.io/badge/Python-3.11%2B-e53935?style=flat-square&logo=python&logoColor=ffffff)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-e53935?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Alpha-e53935?style=flat-square)](#)

> **স্বয়ংক্রিয় দৈনিক গবেষণাপত্র আবিষ্কার, LLM-চালিত মূল্যায়ন, URL/শিরোনাম যাচাই এবং ইনজেকশন রক্ষা।**

> **English version:** [README.md](README.md)

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M5 3h14l-7 14z" fill="white"/>
</svg> দ্রুত শুরু করুন (Quick Start)

```bash
# ১. ডিপেন্ডেন্সি ইনস্টল করুন
pip install -r requirements.txt

# ২. এনভায়রনমেন্ট কনফিগার করুন (SMTP + LLM সেটিংস)
cp .env.example .env
# .env ফাইলে আপনার SMTP ক্রেডেন্সিয়াল ও মডেল বেস URL পূরণ করুন

# ৩. টেস্ট স্যুট চালান
python -m pytest tests/ -v

# ৪. এজেন্ট চালান (ম্যানুয়াল / ড্রাই-রান)
python -m research_agent.agent
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-1 16H6v-4h12zm0-5H6V9h12z" fill="white"/>
</svg> এজেন্টের অভ্যন্তরীণ কাজসমূহ (What's Inside)

| মডিউল | কাজ | অবস্থা |
|--------|------|--------|
| `config.py` | এনভায়রনমেন্ট ভ্যারিয়েবল লোডিং + ডিফল্ট সেটিংস | ✅ সম্পূর্ণ |
| `database.py` | SQLite টেকসই স্মৃতি (WAL মোড, CRUD, মাইগ্রেশন) | ✅ সম্পূর্ণ |
| `models.py` | ডেটা মডেল (Paper, Evaluation, EmailRecord, RunRecord) | ✅ সম্পূর্ণ |
| `tools/search.py` | arXiv API + ব্লগ RSS সার্চ (২৪ ঘন্টার উইন্ডো) | ✅ সম্পূর্ণ |
| `tools/fetch.py` | BeautifulSoup HTML মেটাডেটা এক্সট্রাকশন | ✅ সম্পূর্ণ |
| `tools/read_interest.py` | JSON আগ্রহ প্রোফাইল লোডার | ✅ সম্পূর্ণ |
| `tools/check_previous.py` | SQLite মাধ্যমে ডুপ্লিকেট শনাক্তকরণ | ✅ সম্পূর্ণ |
| `tools/send_email.py` | SMTP পাঠানকারী TLS + স্থির রিসিপিয়েন্ট | ✅ সম্পূর্ণ |
| `agent.py` | মূল অর্কেস্ট্রেশন লুপ (সার্চ → ফিল্টার → ফেচ → গার্ডরেইল → মূল্যায়ন → ইমেইল) | ⏳ প্রক্রিয়াধীন |

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 2l-4 4h3v5h-2v4h2v5h-3l4 4 4-4h-3v-5h2v-4h-2V7h3z" fill="white"/>
</svg> বৈশিষ্ট্যসমূহ (Features)

- **arXiv + ব্লগ সার্চ** — গত ২৪ ঘন্টায় প্রকাশিত নতুন পেপার খুঁজে বের করা
- **LLM-চালিত প্রাসঙ্গিকতা স্কোরিং** (০-১০০%) — আপনার আগ্রহ প্রোফাইল অনুযায়ী
- **URL/শিরোনাম যাচাই** — হ্যালুসিনেটেড লিংক ও মিসম্যাচ শিরোনাম বন্ধ
- **ডুপ্লিকেট শনাক্তকরণ** — একই পেপার দুবার পাঠানো হয় না
- **ইনজেকশন রক্ষা** — পেপার সারাংশের প্রম্পট ইনজেকশন বাতিল
- **ইমেইল ডাইজেস্ট** — শীর্ষ ৫ পেপার কারণ ও ক্লিক্যাবল লিংকসহ
- **টেকসই স্মৃতি** — কী পড়েছেন এবং কী মূল্যায়ন করেছেন ট্র্যাক (SQLite)
- **১০ মিনিটের নিচে চলে** — রেট লিমিট ও টাইমআউটসহ
- **ছোট, টেস্টযোগ্য কোডবেস** — ১৪/১৫ ইউনিট টেস্ট পাস

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M4 14h4v-4H4v4zm0 5h4v-4H4v4zm0-3h4v-9H4v9zm5-9v8h4V5h-4z" fill="white"/>
</svg> প্রকল্পের গঠন (Project Structure)

```
research_agent/
├── config.py             # কনফিগারেশন + এনভায়রনমেন্ট লোডিং
├── database.py           # SQLite সংযোগ + মাইগ্রেশন
├── models.py             # ডেটা ক্লাস (Paper/Evaluation/Email/Run)
└── tools/
    ├── __init__.py       # টুল রপ্তানি
    ├── search.py         # arXiv + ব্লগ সার্চ
    ├── fetch.py          # HTML মেটাডেটা এক্সট্রাকশন
    ├── read_interest.py  # আগ্রহ প্রোফাইল লোডার
    ├── check_previous.py # ডুপ্লিকেট শনাক্তকরণ
    └── send_email.py     # SMTP ইমেইল পাঠানকারী
tests/
├── test_config.py        # ২/২ পাস
├── test_database.py      # ৬/৬ পাস
└── test_tools.py         # ৬/৭ পাস (SMTP মক সমস্যা অপেক্ষান)
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z" fill="white"/>
</svg> টেস্টিং (Testing)

```bash
python -m pytest tests/ -v
```

| টেস্ট ফাইল | ফলাফল |
|------------|--------|
| `test_config.py` | ২/২ পাস |
| `test_database.py` | ৬/৬ পাস |
| `test_tools.py` | ৬/৭ পাস (একটি SMTP মক সমস্যা, অপেক্ষান) |

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M19 2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 16H5V4h14v14zm-7-4c0 .55-.45 1-1 1s-1-.45-1-1V7c0-.55.45-1 1-1s1 .45 1 1z" fill="white"/>
</svg> প্রয়োজনীয় আusele (Requirements)

- Python 3.11+
- `pytest>=7.0.0`
- `requests>=2.31.0`
- `beautifulsoup4>=4.12.0`
- `smtplib` (Python স্ট্যান্ডার্ড লাইব্রেরী)

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M11 17q0 6 0 12l7-12-7-12zM12 0Q8 0 7 1.2t-2 3.2t-.5 4.5t0 5 0.5 4.5t2 3.2t1 1.2t5 0t1-1.2t2-3.2t0.5-4.5t0-5t-0.5-4.5T16 4.4T14 1.2T12 0zm-1 20q0-.9-.9-1.8t-2.2-1.8t-2.7 0t-2.2 1.8t-.9 1.8q0 2.25 1.8 3.6t3.6 0t3.6-3.6t-1.8-3.6zM12 6.4q-.45 0-.75-.3t-.3-.75t0-.75.3-.75.75-.3t.75.3t.3.75t0 .75-.3.75-.75.3z" fill="white"/>
</svg> এনভায়রনমেন্ট ভ্যারিয়েবল (Environment Variables)

`.env.example` কে `.env` এ কপি করুন এবং পূরণ করুন:

```bash
# LLM কনফিগারেশন
MODEL_BASE_URL=http://127.0.0.1:31415/v1
MODEL_NAME=free-api
API_KEY=your-free-llm-api-key-or-blank

# ইমেইল কনফিগারেশন
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SENDER_EMAIL=your_email@gmail.com
RECIPIENT_EMAIL=your_email@gmail.com

# রানটাইম সীমাবদ্ধতা
MAX_RUNTIME_MINUTES=10
MAX_PAPERS_PER_RUN=20
MIN_RELEVANCE_SCORE=0.7
```

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5zm-3 6l-2-3v3l2 3zm4-3l2 3v-3l-2-3zm3 6.18L13 16l-3 1v-4l3 1z" fill="white"/>
</svg> লাইসেন্স (License)

**MIT লাইসেন্স** — বিস্তারিত জানতে [LICENSE](LICENSE) ফাইলটি দেখুন।

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M13 2h-6l-2 2V4H2v16h20V4h-2v2l-2-2h-6zm-2 16l-4-4h12l-4 4zm4-16h-8l-1 1h10l-1-1z" fill="white"/>
</svg> অবদান (Contributing)

পুল রিকোয়েস্ট স্বাগত। বাগ বা ফিচার রিপোর্টের জন্য ইস্যু খুলুন, তারপর পুল রিকোয়েস্ট জমা দিন।

---

## <svg width="20" height="20" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
  <circle cx="12" cy="12" r="10" fill="#e53935"/>
  <path d="M20 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4l-8 5-8-5V6l8 5 8-5v2z" fill="white"/>
</svg> যোগাযোগ (Contact)

- GitHub: [@nasrulahsannayem](https://github.com/nasrulahsannayem)
- রিপোজিটরি: [Claude-Code-research-agent](https://github.com/nasrulahsannayem/Claude-Code-research-agent)

---

<p align="center">
  <svg width="200" height="4" viewBox="0 0 200 4" xmlns="http://www.w3.org/2000/svg">
    <rect width="50%" height="4" fill="#e53935" rx="2"/>
    <rect x="50%" width="50%" height="4" fill="#e53935" rx="2" opacity="0.3"/>
  </svg>
</p>

<p align="center" style="color: #888;">
  তৈরি করা হয়েছে <svg width="16" height="16" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" style="vertical-align: middle;">
    <circle cx="12" cy="12" r="10" fill="#e53935"/>
    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-4-4h8l-4 4zm0-5l-4-4h8l-4 4z" fill="white"/>
  </svg> Claude Code দিয়ে
</p>