"""Comptes et historique, enregistrés dans une base SQLite locale."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

DB = os.getenv("CAMPUSAI_DB", str(Path(__file__).resolve().parents[1] / "campusai.db"))


def _run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS users "
                    "(name TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
        con.execute("CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, user TEXT, "
                    "title TEXT, messages TEXT, share TEXT)")
        return con.execute(sql, args).fetchall()


def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def create_user(name, password):
    """Retourne False si le nom est déjà pris."""
    salt = os.urandom(16)
    try:
        _run("INSERT INTO users VALUES (?, ?, ?)", (name, salt, _hash(password, salt)))
        return True
    except sqlite3.IntegrityError:
        return False


def check_user(name, password):
    rows = _run("SELECT salt, hash FROM users WHERE name = ?", (name,))
    return bool(rows) and hmac.compare_digest(rows[0][1], _hash(password, rows[0][0]))


def save_chat(chat_id, user, messages):
    _run("INSERT INTO chats VALUES (?, ?, ?, ?, NULL) "
         "ON CONFLICT(id) DO UPDATE SET messages = excluded.messages",
         (chat_id, user, messages[0]["text"][:40], json.dumps(messages)))


def list_chats(user):
    return _run("SELECT id, title FROM chats WHERE user = ? ORDER BY rowid DESC", (user,))


def load_chat(chat_id, user):
    rows = _run("SELECT messages FROM chats WHERE id = ? AND user = ?", (chat_id, user))
    return json.loads(rows[0][0]) if rows else []


def share_chat(chat_id, user):
    """Crée (une seule fois) le code secret du lien de partage."""
    _run("UPDATE chats SET share = COALESCE(share, ?) WHERE id = ? AND user = ?",
         (secrets.token_urlsafe(16), chat_id, user))
    return _run("SELECT share FROM chats WHERE id = ? AND user = ?", (chat_id, user))[0][0]


def shared_chat(token):
    rows = _run("SELECT messages FROM chats WHERE share = ?", (token,))
    return json.loads(rows[0][0]) if rows else None