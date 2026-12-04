"""研究原文的本地 SQLite 存储。"""

import json
import sqlite3
from contextlib import contextmanager


import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / ".env")
PROJECT_ROOT = (
    Path(os.getenv("MEDIA_ANALYSIS_WORKSPACE", Path.cwd())).expanduser().resolve()
)
load_dotenv(PROJECT_ROOT / ".env")
PROJECT_DATA_ROOT = PROJECT_ROOT / "data"
PROJECT_CACHE_ROOT = PROJECT_ROOT / "cache"


@contextmanager
def database():
    """打开本地研究库。"""
    PROJECT_DATA_ROOT.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(PROJECT_DATA_ROOT / "analysis.sqlite") as connection:
        connection.row_factory = sqlite3.Row
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS scripts (
            aweme_id TEXT PRIMARY KEY, payload TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        yield connection


def list_saved_script_ids() -> list[str]:
    """返回已保存作品标识，供采集去重。"""
    with database() as connection:
        return [row[0] for row in connection.execute("SELECT aweme_id FROM scripts")]


def load_saved_scripts(work_ids: list[str]) -> dict[str, dict]:
    """按作品ID读取已有原文，供重复研究时复用。"""
    with database() as connection:
        records = {}
        for work_id in work_ids:
            row = connection.execute("SELECT payload FROM scripts WHERE aweme_id=?", (work_id,)).fetchone()
            if row:
                records[work_id] = json.loads(row[0])
        return records


def save_transcribed_scripts(records: list[dict]) -> dict:
    """按作品标识去重保存原文。"""
    inserted = 0
    with database() as connection:
        for record in records:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO scripts(aweme_id,payload) VALUES(?,?)",
                (record["aweme_id"], json.dumps(record, ensure_ascii=False)),
            )
            inserted += cursor.rowcount
    return {
        "records": records,
        "inserted_count": inserted,
        "duplicate_count": len(records) - inserted,
    }
