import secrets
import sqlite3

from contextlib import closing
from datetime import UTC, datetime, timedelta
from pathlib import Path

from contracts.validators import (
    ContractValidationError,
    validate_session_context
)


class SessionStore:

    def __init__(self, database_path, ttl_seconds=7200):
        if type(ttl_seconds) is not int or ttl_seconds <= 0:
            raise ValueError("Session duration must be a positive integer")

        self.database_path = Path(database_path)
        self.ttl_seconds = ttl_seconds

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with closing(self.connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    resume_id TEXT,
                    input_mode TEXT,
                    data_snapshot TEXT,
                    processing_status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL
                )
            """)
            db.commit()

    def create(self):
        self.purge_expired()

        now = datetime.now(UTC)
        expires = now + timedelta(seconds=self.ttl_seconds)

        context = {
            "session_id": secrets.token_urlsafe(32),
            "resume_id": None,
            "input_mode": None,
            "data_snapshot": None,
            "processing_status": "idle",
            "created_at": now.isoformat(),
            "updated_at": now.isoformat(),
            "expires_at": expires.isoformat()
        }

        validate_session_context(context)

        with closing(self.connect()) as db:
            db.execute("""
                INSERT INTO sessions (
                    session_id,
                    resume_id,
                    input_mode,
                    data_snapshot,
                    processing_status,
                    created_at,
                    updated_at,
                    expires_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, tuple(context.values()))

            db.commit()

        return context

    def get(self, session_id):
        now = datetime.now(UTC).isoformat()

        with closing(self.connect()) as db:
            row = db.execute("""
                SELECT * FROM sessions
                WHERE session_id = ?
                AND expires_at > ?
            """, (session_id, now)).fetchone()

        if row is None:
            return None

        context = dict(row)

        try:
            validate_session_context(context)

        except ContractValidationError:
            return None

        if datetime.fromisoformat(context["expires_at"]) <= datetime.now(UTC):
            return None

        return context

    def delete(self, session_id):
        with closing(self.connect()) as db:
            result = db.execute(
                "DELETE FROM sessions WHERE session_id = ?",
                (session_id,)
            )
            db.commit()

        return result.rowcount > 0

    def purge_expired(self):
        now = datetime.now(UTC).isoformat()

        with closing(self.connect()) as db:
            result = db.execute(
                "DELETE FROM sessions WHERE expires_at <= ?",
                (now,)
            )
            db.commit()

        return result.rowcount