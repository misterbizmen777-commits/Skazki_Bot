"""Простая база на SQLite: кто сколько сказок может получить."""

from __future__ import annotations

import os
import sqlite3
import time

DB_PATH = os.getenv("DB_PATH", "data/skazki.db")

SUB_TALES = int(os.getenv("SUB_TALES", "15"))  # сказок в месяц по подписке


def _conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init() -> None:
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                lang TEXT DEFAULT 'ru',
                free_used INTEGER DEFAULT 0,
                credits INTEGER DEFAULT 0,
                sub_until INTEGER DEFAULT 0,
                sub_left INTEGER DEFAULT 0,
                created INTEGER
            );
            CREATE TABLE IF NOT EXISTS payments (
                charge_id TEXT PRIMARY KEY,
                user_id INTEGER,
                payload TEXT,
                stars INTEGER,
                created INTEGER
            );
            CREATE TABLE IF NOT EXISTS tales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                child TEXT,
                theme TEXT,
                title TEXT,
                created INTEGER
            );
            """
        )


def get_user(uid: int) -> sqlite3.Row:
    with _conn() as c:
        c.execute("INSERT OR IGNORE INTO users (id, created) VALUES (?, ?)", (uid, int(time.time())))
        return c.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def set_lang(uid: int, lang: str) -> None:
    get_user(uid)
    with _conn() as c:
        c.execute("UPDATE users SET lang = ? WHERE id = ?", (lang, uid))


def has_sub(u: sqlite3.Row) -> bool:
    return u["sub_until"] > time.time() and u["sub_left"] > 0


def can_make_tale(uid: int) -> bool:
    u = get_user(uid)
    return not u["free_used"] or u["credits"] > 0 or has_sub(u)


def spend_tale(uid: int) -> None:
    """Списывает одну сказку: сначала бесплатную, потом подписку, потом купленные."""
    u = get_user(uid)
    with _conn() as c:
        if not u["free_used"]:
            c.execute("UPDATE users SET free_used = 1 WHERE id = ?", (uid,))
        elif has_sub(u):
            c.execute("UPDATE users SET sub_left = sub_left - 1 WHERE id = ?", (uid,))
        else:
            c.execute("UPDATE users SET credits = MAX(credits - 1, 0) WHERE id = ?", (uid,))


def refund_tale(uid: int) -> None:
    """Возвращает сказку, если её не удалось сделать."""
    with _conn() as c:
        c.execute("UPDATE users SET credits = credits + 1 WHERE id = ?", (uid,))


def add_payment(uid: int, charge_id: str, payload: str, stars: int, sub_until: int | None) -> bool:
    """Записывает оплату. Возвращает False, если такая оплата уже была."""
    with _conn() as c:
        try:
            c.execute(
                "INSERT INTO payments VALUES (?, ?, ?, ?, ?)", (charge_id, uid, payload, stars, int(time.time()))
            )
        except sqlite3.IntegrityError:
            return False
        if payload.startswith("pack"):
            n = int(payload.split(":")[1])
            c.execute("UPDATE users SET credits = credits + ? WHERE id = ?", (n, uid))
        elif payload == "sub":
            until = sub_until or int(time.time()) + 30 * 86400
            c.execute("UPDATE users SET sub_until = ?, sub_left = ? WHERE id = ?", (until, SUB_TALES, uid))
        return True


def log_tale(uid: int, child: str, theme: str, title: str) -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO tales (user_id, child, theme, title, created) VALUES (?, ?, ?, ?, ?)",
            (uid, child, theme, title, int(time.time())),
        )


def stats() -> dict:
    with _conn() as c:
        return {
            "users": c.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "tales": c.execute("SELECT COUNT(*) FROM tales").fetchone()[0],
            "payments": c.execute("SELECT COUNT(*) FROM payments").fetchone()[0],
            "stars": c.execute("SELECT COALESCE(SUM(stars), 0) FROM payments").fetchone()[0],
        }
