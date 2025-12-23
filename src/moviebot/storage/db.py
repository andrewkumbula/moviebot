from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List


class Storage:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    preferences TEXT DEFAULT '{}',
                    favorites TEXT DEFAULT '[]',
                    history TEXT DEFAULT '[]'
                )
                """
            )
            conn.commit()

    def _ensure_user(self, user_id: int) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
                (user_id,),
            )
            conn.commit()

    def save_favorite(self, user_id: int, item: Dict[str, Any]) -> None:
        self._ensure_user(user_id)
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT favorites FROM users WHERE user_id = ?",
                (user_id,),
            )
            current = json.loads(cur.fetchone()[0])
            current.append(item)
            conn.execute(
                "UPDATE users SET favorites = ? WHERE user_id = ?",
                (json.dumps(current), user_id),
            )
            conn.commit()

    def get_favorites(self, user_id: int) -> List[Dict[str, Any]]:
        self._ensure_user(user_id)
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT favorites FROM users WHERE user_id = ?",
                (user_id,),
            )
            return json.loads(cur.fetchone()[0])

    def add_history(self, user_id: int, item: Dict[str, Any]) -> None:
        self._ensure_user(user_id)
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT history FROM users WHERE user_id = ?",
                (user_id,),
            )
            current = json.loads(cur.fetchone()[0])
            current.append(item)
            conn.execute(
                "UPDATE users SET history = ? WHERE user_id = ?",
                (json.dumps(current), user_id),
            )
            conn.commit()

    def get_history(self, user_id: int) -> List[Dict[str, Any]]:
        self._ensure_user(user_id)
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "SELECT history FROM users WHERE user_id = ?",
                (user_id,),
            )
            return json.loads(cur.fetchone()[0])
