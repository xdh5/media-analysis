"""作者名单和研究原文的本地 SQLite 存储。"""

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
        CREATE TABLE IF NOT EXISTS authors (
            sec_user_id TEXT PRIMARY KEY, profile_url TEXT NOT NULL,
            display_name TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS scripts (
            aweme_id TEXT PRIMARY KEY, payload TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        yield connection


def list_source_authors() -> list[dict]:
    """按添加顺序返回作者名单。"""
    with database() as connection:
        return [
            dict(row)
            for row in connection.execute(
                "SELECT * FROM authors ORDER BY created_at, sec_user_id"
            )
        ]


def add_source_author(
    *, sec_user_id: str, profile_url: str, display_name: str = ""
) -> dict:
    """保存作者主页和显示名。"""
    with database() as connection:
        connection.execute(
            "INSERT INTO authors(sec_user_id,profile_url,display_name) VALUES(?,?,?) "
            "ON CONFLICT(sec_user_id) DO UPDATE SET profile_url=excluded.profile_url, "
            "display_name=excluded.display_name,updated_at=CURRENT_TIMESTAMP",
            (sec_user_id, profile_url, display_name),
        )
        return dict(
            connection.execute(
                "SELECT * FROM authors WHERE sec_user_id=?", (sec_user_id,)
            ).fetchone()
        )


def remove_source_author(sec_user_id: str) -> dict:
    """删除作者名单中的一位作者。"""
    with database() as connection:
        row = connection.execute(
            "SELECT * FROM authors WHERE sec_user_id=?", (sec_user_id,)
        ).fetchone()
        if row is None:
            raise ValueError("作者不存在")
        connection.execute("DELETE FROM authors WHERE sec_user_id=?", (sec_user_id,))
        return dict(row)


def list_saved_script_ids() -> list[str]:
    """返回已保存作品标识，供采集去重。"""
    with database() as connection:
        return [row[0] for row in connection.execute("SELECT aweme_id FROM scripts")]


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
