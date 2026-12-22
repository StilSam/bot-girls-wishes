import logging
from typing import Optional

import aiosqlite

from bot.config import DB_PATH


DEFAULT_CATEGORIES = [
    ("На праздник (ДР, НГ, ...)", "🎉"),
    ("Куда поехать", "✈️"),
    ("Событие (театр, кино, ...)", "🎭"),
    ("Купить в квартиру", "🏠"),
    ("Просто хочу", "💝"),
]


async def get_db() -> aiosqlite.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA foreign_keys = ON")
    return db


async def init_db() -> None:
    # Все таблицы создаются лениво при запуске бота.
    db = await get_db()
    try:
        await db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                emoji TEXT,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS wishes (
                id INTEGER PRIMARY KEY,
                text TEXT NOT NULL,
                category_id INTEGER,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_wishes_user_category
                ON wishes(user_id, category_id);
            """
        )
        for name, emoji in DEFAULT_CATEGORIES:
            # INSERT OR IGNORE сохраняет категории при повторном запуске.
            await db.execute(
                "INSERT OR IGNORE INTO categories(name, emoji) VALUES (?, ?)",
                (name, emoji),
            )
        await db.commit()
    except Exception:
        await db.rollback()
        logging.exception("Ошибка инициализации базы данных")
        raise
    finally:
        await db.close()
