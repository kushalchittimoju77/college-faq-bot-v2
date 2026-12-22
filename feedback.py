"""Saves Yes and No taps. It never saves names or the student's question."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "feedback.db"


def _connect():
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS feedback (faq_id TEXT, helpful INTEGER, voted_at TEXT)")
    return db


def save_vote(faq_id, helpful):
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    with closing(_connect()) as db, db:
        db.execute("INSERT INTO feedback VALUES (?, ?, ?)", (faq_id, int(helpful), now))


def count_votes(faq_id, since=None):
    """Return (yes, no) for one answer, counting only votes after `since`."""
    start = since.isoformat(sep=" ", timespec="seconds") if since else ""
    with closing(_connect()) as db:
        yes, total = db.execute(
            "SELECT COALESCE(SUM(helpful), 0), COUNT(*) FROM feedback WHERE faq_id = ? AND voted_at >= ?",
            (faq_id, start),
        ).fetchone()
    return yes, total - yes
