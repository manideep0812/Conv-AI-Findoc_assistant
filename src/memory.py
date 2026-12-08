"""SQLite state, bounded dialogue history and execution traces."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone

from src.schemas import ActiveContext, ConversationMessage, SessionState, TurnTrace

ROOT = Path(__file__).resolve().parents[1]


def now():
    return datetime.now(timezone.utc).isoformat()


class MemoryStore:
    def __init__(self, path=ROOT / 'data' / 'sessions.sqlite3'):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as conn, conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL, active_context_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
                    role TEXT NOT NULL, content TEXT NOT NULL, status TEXT,
                    source_ids_json TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS traces (
                    trace_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
                    trace_json TEXT NOT NULL, created_at TEXT NOT NULL
                );
            ''')

    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        conn.execute('PRAGMA foreign_keys=ON')
        return conn

    def load_state(self, session_id):
        with closing(self.connect()) as conn:
            row = conn.execute('SELECT active_context_json FROM sessions WHERE session_id=?', (session_id,)).fetchone()
            rows = conn.execute('''SELECT role, content, status, source_ids_json FROM messages
                WHERE session_id=? ORDER BY message_id DESC LIMIT 6''', (session_id,)).fetchall()
        return SessionState(session_id=session_id,
            active_context=ActiveContext.model_validate_json(row[0]) if row else ActiveContext(),
            recent_messages=[ConversationMessage(role=r[0], content=r[1], status=r[2],
                source_ids=json.loads(r[3])) for r in reversed(rows)])

    def append_turn(self, session_id, question, response, trace, active_context=None):
        timestamp = now()
        with closing(self.connect()) as conn, conn:
            conn.execute('INSERT OR IGNORE INTO sessions VALUES (?, ?, ?, ?)',
                (session_id, timestamp, timestamp, ActiveContext().model_dump_json()))
            if active_context is not None:
                conn.execute('UPDATE sessions SET active_context_json=?, updated_at=? WHERE session_id=?',
                    (active_context.model_dump_json(), timestamp, session_id))
            else:
                conn.execute('UPDATE sessions SET updated_at=? WHERE session_id=?', (timestamp, session_id))
            # Empty input has a trace, but is not a valid ConversationMessage.
            if question.strip():
                conn.executemany('''INSERT INTO messages(session_id, role, content, status,
                    source_ids_json, created_at) VALUES (?, ?, ?, ?, ?, ?)''', [
                    (session_id, 'user', question, None, '[]', timestamp),
                    (session_id, 'assistant', response.answer, response.status,
                     json.dumps([c.chunk_id for c in response.citations]), timestamp),
                ])
            conn.execute('INSERT INTO traces VALUES (?, ?, ?, ?)',
                (trace.trace_id, session_id, trace.model_dump_json(), timestamp))

    def get_trace(self, trace_id, session_id):
        with closing(self.connect()) as conn:
            row = conn.execute('SELECT trace_json FROM traces WHERE trace_id=? AND session_id=?',
                (trace_id, session_id)).fetchone()
        return TurnTrace.model_validate_json(row[0]) if row else None

    def reset_session(self, session_id):
        with closing(self.connect()) as conn, conn:
            conn.execute('DELETE FROM sessions WHERE session_id=?', (session_id,))
