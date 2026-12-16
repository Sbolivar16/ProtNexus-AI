"""Lightweight SQLite cache for STRING, UniProt, and RCSB PDB responses."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Optional


DEFAULT_CACHE_PATH = Path(__file__).resolve().parent.parent.parent / "cache" / "bio_cache.sqlite"


class BioCache:
    """Thread-safe local key-value cache backed by SQLite."""

    def __init__(self, db_path: Optional[Path] = None, default_ttl_seconds: int = 86400 * 7) -> None:
        self.db_path = Path(db_path) if db_path else DEFAULT_CACHE_PATH
        self.default_ttl = default_ttl_seconds
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path), timeout=10)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cache_entries (
                    cache_key TEXT PRIMARY KEY,
                    namespace TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def make_key(namespace: str, raw_key: str) -> str:
        digest = hashlib.sha256(f"{namespace}:{raw_key}".encode("utf-8")).hexdigest()
        return f"{namespace}:{digest}"

    def get(self, namespace: str, raw_key: str) -> Optional[Any]:
        key = self.make_key(namespace, raw_key)
        now = time.time()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload, expires_at FROM cache_entries WHERE cache_key = ?",
                (key,),
            ).fetchone()
        if not row:
            return None
        payload_str, expires_at = row
        if expires_at < now:
            return None
        try:
            return json.loads(payload_str)
        except json.JSONDecodeError:
            return None

    def set(self, namespace: str, raw_key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        key = self.make_key(namespace, raw_key)
        now = time.time()
        ttl = self.default_ttl if ttl_seconds is None else ttl_seconds
        payload_str = json.dumps(value, ensure_ascii=False)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO cache_entries (cache_key, namespace, payload, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (key, namespace, payload_str, now, now + ttl),
            )
            conn.commit()
