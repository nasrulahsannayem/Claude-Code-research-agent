import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Tuple
from .models import Paper, Evaluation, EmailRecord, RunRecord


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self._init_db()

    def _init_db(self):
        """Initialize database with tables and WAL mode"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._create_tables()

    def _create_tables(self):
        """Create all tables if they don't exist"""
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS papers (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                authors TEXT NOT NULL,
                abstract TEXT NOT NULL,
                url TEXT NOT NULL,
                pdf_url TEXT,
                published TEXT NOT NULL,
                source TEXT DEFAULT 'arxiv',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paper_id TEXT NOT NULL,
                relevance REAL NOT NULL,
                reason TEXT NOT NULL,
                keywords_matched TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (paper_id) REFERENCES papers (id)
            );

            CREATE TABLE IF NOT EXISTS emails_sent (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                paper_id TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                recipient TEXT NOT NULL,
                subject TEXT NOT NULL,
                message_id TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (paper_id) REFERENCES papers (id)
            );

            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at TEXT NOT NULL,
                ended_at TEXT,
                papers_found INTEGER NOT NULL,
                papers_evaluated INTEGER NOT NULL,
                papers_sent INTEGER NOT NULL,
                success INTEGER NOT NULL,
                error_message TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_papers_published ON papers(published);
            CREATE INDEX IF NOT EXISTS idx_evaluations_paper_id ON evaluations(paper_id);
            CREATE INDEX IF NOT EXISTS idx_emails_paper_id ON emails_sent(paper_id);
            CREATE INDEX IF NOT EXISTS idx_runs_started ON runs(started_at);
        """)
        self.conn.commit()

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def insert_paper(self, paper: Paper) -> bool:
        """Insert paper, return True if new, False if duplicate"""
        try:
            cursor = self.conn.execute("""
                INSERT OR IGNORE INTO papers (id, title, authors, abstract, url, pdf_url, published, source)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                paper.id, paper.title, "|".join(paper.authors), paper.abstract,
                paper.url, paper.pdf_url, paper.published.isoformat(), paper.source
            ))
            self.conn.commit()
            return cursor.rowcount == 1
        except Exception:
            self.conn.rollback()
            return False

    def get_paper(self, paper_id: str) -> Optional[Paper]:
        """Get paper by ID"""
        row = self.conn.execute("""
            SELECT id, title, authors, abstract, url, pdf_url, published, source
            FROM papers WHERE id = ?
        """, (paper_id,)).fetchone()

        if not row:
            return None

        return Paper(
            id=row[0],
            title=row[1],
            authors=row[2].split("|") if row[2] else [],
            abstract=row[3],
            url=row[4],
            pdf_url=row[5],
            published=datetime.fromisoformat(row[6]),
            source=row[7]
        )

    def save_evaluation(self, evaluation: Evaluation) -> int:
        """Save evaluation, return row ID"""
        cursor = self.conn.execute("""
            INSERT INTO evaluations (paper_id, relevance, reason, keywords_matched)
            VALUES (?, ?, ?, ?)
        """, (
            evaluation.paper_id, evaluation.relevance, evaluation.reason,
            "|".join(evaluation.keywords_matched)
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_sent_paper_ids(self) -> List[str]:
        """Get list of paper IDs already emailed"""
        rows = self.conn.execute("SELECT paper_id FROM emails_sent").fetchall()
        return [row[0] for row in rows]

    def log_email(self, email_record: EmailRecord) -> int:
        """Log sent email, return row ID"""
        cursor = self.conn.execute("""
            INSERT INTO emails_sent (paper_id, sent_at, recipient, subject, message_id)
            VALUES (?, ?, ?, ?, ?)
        """, (
            email_record.paper_id,
            email_record.sent_at.isoformat(),
            email_record.recipient,
            email_record.subject,
            email_record.message_id
        ))
        self.conn.commit()
        return cursor.lastrowid

    def log_run(self, run: RunRecord) -> int:
        """Log run results, return row ID"""
        cursor = self.conn.execute("""
            INSERT INTO runs (started_at, ended_at, papers_found, papers_evaluated, papers_sent, success, error_message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            run.started_at.isoformat(),
            run.ended_at.isoformat() if run.ended_at else None,
            run.papers_found,
            run.papers_evaluated,
            run.papers_sent,
            1 if run.success else 0,
            run.error_message
        ))
        self.conn.commit()
        return cursor.lastrowid

    def get_new_papers(self, since: datetime, limit: int = 100) -> List[Paper]:
        """Get papers published since given datetime"""
        rows = self.conn.execute("""
            SELECT id, title, authors, abstract, url, pdf_url, published, source
            FROM papers
            WHERE published > ?
            ORDER BY published DESC
            LIMIT ?
        """, (since.isoformat(), limit)).fetchall()

        return [
            Paper(
                id=row[0],
                title=row[1],
                authors=row[2].split("|") if row[2] else [],
                abstract=row[3],
                url=row[4],
                pdf_url=row[5],
                published=datetime.fromisoformat(row[6]),
                source=row[7]
            )
            for row in rows
        ]

    def execute(self, sql: str, params: Tuple = ()) -> List[Tuple]:
        """Execute raw SQL for testing/debugging"""
        cursor = self.conn.execute(sql, params)
        return cursor.fetchall()