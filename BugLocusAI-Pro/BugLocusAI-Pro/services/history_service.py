import os
import sqlite3
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "buglocus_users.db")


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_history_db():
    conn = _conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL DEFAULT 'untitled.py',
            lines INTEGER NOT NULL DEFAULT 0,
            bug_count INTEGER NOT NULL DEFAULT 0,
            critical_count INTEGER NOT NULL DEFAULT 0,
            high_count INTEGER NOT NULL DEFAULT 0,
            medium_count INTEGER NOT NULL DEFAULT 0,
            low_count INTEGER NOT NULL DEFAULT 0,
            score INTEGER NOT NULL DEFAULT 100,
            bugs_json TEXT NOT NULL DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            kind TEXT DEFAULT 'info',
            read_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def _counts(bugs):
    counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    for bug in bugs:
        sev = str(bug.get("severity", "LOW")).upper()
        if sev in counts:
            counts[sev] += 1
    return counts


def save_scan(user_id, filename, code, bugs, score):
    init_history_db()
    counts = _counts(bugs)
    conn = _conn()
    cur = conn.execute("""
        INSERT INTO scan_history
        (user_id, filename, lines, bug_count, critical_count, high_count,
         medium_count, low_count, score, bugs_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id, (filename or "untitled.py")[:120], len(code.splitlines()), len(bugs),
        counts["CRITICAL"], counts["HIGH"], counts["MEDIUM"], counts["LOW"],
        max(0, min(100, int(score))), json.dumps(bugs, ensure_ascii=False)
    ))
    scan_id = cur.lastrowid
    kind = "success" if not bugs else ("critical" if counts["CRITICAL"] else "warning")
    conn.execute(
        "INSERT INTO notifications (user_id,title,message,kind) VALUES (?,?,?,?)",
        (user_id, "Scan completed", f"{filename or 'untitled.py'} finished with {len(bugs)} finding(s) and a {int(score)}/100 score.", kind)
    )
    conn.commit()
    conn.close()
    return scan_id


def get_user_stats(user_id):
    init_history_db()
    conn = _conn()
    row = conn.execute("""
        SELECT COUNT(*) AS scans,
               COALESCE(SUM(bug_count),0) AS bugs,
               COALESCE(SUM(critical_count),0) AS critical,
               COALESCE(SUM(high_count),0) AS high,
               COALESCE(SUM(medium_count),0) AS medium,
               COALESCE(SUM(low_count),0) AS low,
               COALESCE(AVG(score),100) AS avg_score,
               COALESCE(MAX(score),100) AS best_score
        FROM scan_history WHERE user_id=?
    """, (user_id,)).fetchone()
    conn.close()
    return dict(row)


def get_recent_scans(user_id, limit=12):
    init_history_db(); conn = _conn()
    rows = conn.execute("""
        SELECT id, filename, lines, bug_count, critical_count, high_count,
               medium_count, low_count, score, created_at
        FROM scan_history WHERE user_id=? ORDER BY id DESC LIMIT ?
    """, (user_id, limit)).fetchall()
    conn.close(); return [dict(r) for r in rows]


def get_scan(user_id, scan_id):
    init_history_db(); conn = _conn()
    row = conn.execute("SELECT * FROM scan_history WHERE id=? AND user_id=?", (scan_id, user_id)).fetchone()
    conn.close()
    if not row: return None
    result = dict(row); result["bugs"] = json.loads(result.pop("bugs_json", "[]")); return result


def get_notifications(user_id, limit=8):
    init_history_db(); conn = _conn()
    rows = conn.execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT ?", (user_id, limit)).fetchall()
    unread = conn.execute("SELECT COUNT(*) FROM notifications WHERE user_id=? AND read_at IS NULL", (user_id,)).fetchone()[0]
    conn.close(); return [dict(r) for r in rows], unread


def mark_notifications_read(user_id):
    init_history_db(); conn = _conn()
    conn.execute("UPDATE notifications SET read_at=CURRENT_TIMESTAMP WHERE user_id=?", (user_id,)); conn.commit(); conn.close()


def compare_scans(user_id, older_id, newer_id):
    older = get_scan(user_id, older_id); newer = get_scan(user_id, newer_id)
    if not older or not newer: return None
    improvement = newer["score"] - older["score"]
    return {
        "older": older, "newer": newer, "score_delta": improvement,
        "bug_delta": newer["bug_count"] - older["bug_count"],
        "critical_delta": newer["critical_count"] - older["critical_count"],
        "high_delta": newer["high_count"] - older["high_count"],
        "improvement": round((older["bug_count"] - newer["bug_count"]) / max(older["bug_count"], 1) * 100, 1)
    }


init_history_db()
