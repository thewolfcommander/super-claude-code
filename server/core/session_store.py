"""Session metadata persistence using SQLite."""

import json
import logging
from datetime import datetime, timezone

import aiosqlite

from config import settings
from models import SessionInfo

logger = logging.getLogger(__name__)

DB_PATH = f"{settings.session_data_dir}/sessions.db"


class SessionStore:
    def __init__(self):
        self._db: aiosqlite.Connection | None = None

    async def initialize(self) -> None:
        import os
        os.makedirs(settings.session_data_dir, exist_ok=True)

        self._db = await aiosqlite.connect(DB_PATH)
        self._db.row_factory = aiosqlite.Row
        await self._db.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                project_dir TEXT NOT NULL,
                model TEXT NOT NULL DEFAULT 'claude-sonnet-4-5-20250929',
                permission_mode TEXT NOT NULL DEFAULT 'acceptEdits',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                total_cost_usd REAL DEFAULT 0.0,
                total_turns INTEGER DEFAULT 0,
                display_name TEXT DEFAULT ''
            )
        """)
        await self._db.commit()
        logger.info("Session store initialized")

    async def close(self) -> None:
        if self._db:
            await self._db.close()

    async def create(self, session: SessionInfo) -> None:
        await self._db.execute(
            """INSERT INTO sessions
               (session_id, project_dir, model, permission_mode, created_at, updated_at,
                total_cost_usd, total_turns, display_name)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                session.session_id,
                session.project_dir,
                session.model,
                session.permission_mode,
                session.created_at.isoformat(),
                session.updated_at.isoformat(),
                session.total_cost_usd,
                session.total_turns,
                session.display_name,
            ),
        )
        await self._db.commit()

    async def get(self, session_id: str) -> SessionInfo | None:
        cursor = await self._db.execute(
            "SELECT * FROM sessions WHERE session_id = ?", (session_id,)
        )
        row = await cursor.fetchone()
        if not row:
            return None
        return self._row_to_session(row)

    async def list_all(self, limit: int = 50, offset: int = 0) -> list[SessionInfo]:
        cursor = await self._db.execute(
            "SELECT * FROM sessions ORDER BY updated_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        rows = await cursor.fetchall()
        return [self._row_to_session(row) for row in rows]

    async def update(self, session_id: str, **kwargs) -> None:
        kwargs["updated_at"] = datetime.now(timezone.utc).isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in kwargs)
        values = list(kwargs.values()) + [session_id]
        await self._db.execute(
            f"UPDATE sessions SET {set_clause} WHERE session_id = ?", values
        )
        await self._db.commit()

    async def delete(self, session_id: str) -> None:
        await self._db.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        await self._db.commit()

    async def count(self) -> int:
        cursor = await self._db.execute("SELECT COUNT(*) FROM sessions")
        row = await cursor.fetchone()
        return row[0]

    def _row_to_session(self, row) -> SessionInfo:
        return SessionInfo(
            session_id=row["session_id"],
            project_dir=row["project_dir"],
            model=row["model"],
            permission_mode=row["permission_mode"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            total_cost_usd=row["total_cost_usd"],
            total_turns=row["total_turns"],
            display_name=row["display_name"],
        )


session_store = SessionStore()
