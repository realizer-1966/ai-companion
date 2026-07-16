"""
SQLite 영구 저장 — 세션 & 대화 이력
서버 재시작 후에도 대화가 유지됩니다.
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent / "companion.db"


def get_db() -> sqlite3.Connection:
    """DB 연결 (WAL 모드로 동시성 향상)"""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """테이블 생성 (최초 1회)"""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id   TEXT PRIMARY KEY,
            user_name    TEXT NOT NULL,
            user_birth   TEXT NOT NULL,
            user_mbti    TEXT NOT NULL,
            user_gender  TEXT NOT NULL,
            persona_name    TEXT NOT NULL,
            persona_birth   TEXT NOT NULL,
            persona_mbti    TEXT NOT NULL,
            persona_gender  TEXT NOT NULL,
            relation        TEXT NOT NULL,
            model           TEXT NOT NULL DEFAULT 'gpt-oss:120b-cloud',
            system_prompt   TEXT NOT NULL,
            created_at      TEXT NOT NULL,
            updated_at      TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS messages (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id  TEXT NOT NULL,
            role        TEXT NOT NULL,   -- 'user' or 'assistant'
            content     TEXT NOT NULL,
            created_at  TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(session_id)
        );

        CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id);
    """)
    conn.commit()
    conn.close()


def save_session(session_id: str, persona_data: dict, system_prompt: str, model: str):
    """세션 정보 저장 (이미 있으면 업데이트)"""
    conn = get_db()
    now = datetime.now().isoformat()
    conn.execute("""
        INSERT INTO sessions (session_id, user_name, user_birth, user_mbti, user_gender,
                              persona_name, persona_birth, persona_mbti, persona_gender,
                              relation, model, system_prompt, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET updated_at = ?
    """, (
        session_id,
        persona_data["user_name"], persona_data["user_birth"], persona_data["user_mbti"], persona_data["user_gender"],
        persona_data["persona_name"], persona_data["persona_birth"], persona_data["persona_mbti"], persona_data["persona_gender"],
        persona_data["relation"], model, system_prompt, now, now,
        now,
    ))
    conn.commit()
    conn.close()


def save_message(session_id: str, role: str, content: str):
    """대화 메시지 저장"""
    conn = get_db()
    now = datetime.now().isoformat()
    conn.execute("""
        INSERT INTO messages (session_id, role, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (session_id, role, content, now))
    conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (now, session_id))
    conn.commit()
    conn.close()


def load_session(session_id: str) -> dict | None:
    """세션 정보 + 대화 이력 불러오기"""
    conn = get_db()
    
    # 세션 정보
    row = conn.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,)).fetchone()
    if not row:
        conn.close()
        return None
    
    # 대화 이력
    msgs = conn.execute(
        "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,)
    ).fetchall()
    conn.close()
    
    chat_history = []
    for m in msgs:
        if m["role"] == "user":
            chat_history.append({"type": "me", "text": m["content"]})
        else:
            chat_history.append({"type": "ai", "name": row["persona_name"], "text": m["content"]})
    
    return {
        "session_id": session_id,
        "user_name": row["user_name"],
        "user_birth": row["user_birth"],
        "user_mbti": row["user_mbti"],
        "user_gender": row["user_gender"],
        "persona_name": row["persona_name"],
        "persona_birth": row["persona_birth"],
        "persona_mbti": row["persona_mbti"],
        "persona_gender": row["persona_gender"],
        "relation": row["relation"],
        "model": row["model"],
        "system_prompt": row["system_prompt"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "chat_history": chat_history,
        "message_count": len(chat_history),
    }


def list_sessions() -> list:
    """모든 세션 목록 (최신순)"""
    conn = get_db()
    rows = conn.execute("""
        SELECT s.session_id, s.persona_name, s.persona_mbti, s.relation,
               s.user_name, s.user_mbti, s.created_at, s.updated_at,
               (SELECT COUNT(*) FROM messages m WHERE m.session_id = s.session_id) as msg_count
        FROM sessions s
        ORDER BY s.updated_at DESC
    """).fetchall()
    conn.close()
    
    return [{
        "session_id": r["session_id"],
        "persona_name": r["persona_name"],
        "persona_mbti": r["persona_mbti"],
        "relation": r["relation"],
        "user_name": r["user_name"],
        "user_mbti": r["user_mbti"],
        "msg_count": r["msg_count"],
        "created_at": r["created_at"],
        "updated_at": r["updated_at"],
    } for r in rows]


def delete_session(session_id: str) -> bool:
    """세션 + 메시지 삭제"""
    conn = get_db()
    conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    cursor = conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def clear_messages(session_id: str) -> bool:
    """세션의 대화 메시지만 삭제 (페르소나 정보는 유지)"""
    conn = get_db()
    cursor = conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    # updated_at 갱신
    from datetime import datetime as _dt
    conn.execute("UPDATE sessions SET updated_at = ? WHERE session_id = ?", (_dt.now().isoformat(), session_id))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted