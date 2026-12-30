"""SQLite persistence layer for analyzed resumes and reports."""

from contextlib import closing
import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "resume_analyzer.db"))


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    with closing(get_connection()) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    target_role TEXT NOT NULL,
                    resume_score INTEGER NOT NULL,
                    ats_score INTEGER NOT NULL,
                    grade TEXT NOT NULL,
                    word_count INTEGER NOT NULL,
                    missing_skills_json TEXT NOT NULL,
                    report_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )


def save_analysis(result: Dict[str, object]) -> int:
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    missing_skills = result["ats_details"]["missing_required"]
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses (
                    filename, target_role, resume_score, ats_score, grade,
                    word_count, missing_skills_json, report_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result["filename"],
                    result["target_role"],
                    int(result["resume_score"]),
                    int(result["ats_score"]),
                    result["grade"],
                    int(result["word_count"]),
                    json.dumps(missing_skills),
                    json.dumps(result),
                    created_at,
                ),
            )
            if cursor.lastrowid is None:
                raise RuntimeError("Failed to retrieve inserted analysis ID.")
            return int(cursor.lastrowid)


def list_analyses(limit: int = 30) -> List[Dict[str, object]]:
    with closing(get_connection()) as conn:
        rows = conn.execute(
            """
            SELECT id, filename, target_role, resume_score, ats_score,
                   grade, word_count, missing_skills_json, created_at
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    items = []
    for row in rows:
        item = dict(row)
        item["missing_skills"] = json.loads(item.pop("missing_skills_json"))
        items.append(item)
    return items


def get_analysis(analysis_id: int) -> Optional[Dict[str, object]]:
    with closing(get_connection()) as conn:
        row = conn.execute(
            "SELECT * FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
    if not row:
        return None
    report = json.loads(row["report_json"])
    report["id"] = row["id"]
    report["created_at"] = row["created_at"]
    return report


def delete_analysis(analysis_id: int) -> bool:
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
            return cursor.rowcount > 0
        