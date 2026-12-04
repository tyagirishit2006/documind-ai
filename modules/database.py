import sqlite3
from pathlib import Path
DB_PATH = Path(__file__).resolve().parents[1] / "database" / "documind.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            page_count INTEGER NOT NULL,
            char_count INTEGER NOT NULL,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_name TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def save_document(name, page_count, char_count):
    with _connect() as conn:
        conn.execute("INSERT INTO documents(name,page_count,char_count) VALUES(?,?,?)", (name,page_count,char_count))

def list_documents():
    with _connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM documents ORDER BY uploaded_at DESC")]

def save_chat(document_name, question, answer):
    with _connect() as conn:
        conn.execute("INSERT INTO chats(document_name,question,answer) VALUES(?,?,?)", (document_name,question,answer))

def list_chats():
    with _connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM chats ORDER BY created_at DESC LIMIT 100")]

def clear_chats():
    with _connect() as conn:
        conn.execute("DELETE FROM chats")
