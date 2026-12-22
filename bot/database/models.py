import logging
from typing import Optional

import aiosqlite

from bot.database.db import get_db


async def ensure_user(user_id: int, username: Optional[str]) -> None:
    db = await get_db()
    try:
        await db.execute(
            """
            INSERT INTO users(user_id, username)
            VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username = excluded.username
            """,
            (user_id, username),
        )
        await db.commit()
    finally:
        await db.close()


async def get_categories() -> list[aiosqlite.Row]:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT id, name, emoji FROM categories ORDER BY id")
        return await cursor.fetchall()
    finally:
        await db.close()


async def category_name_exists(name: str, exclude_id: Optional[int] = None) -> bool:
    db = await get_db()
    try:
        if exclude_id is None:
            cursor = await db.execute(
                "SELECT 1 FROM categories WHERE lower(trim(name)) = lower(trim(?)) LIMIT 1",
                (name,),
            )
        else:
            cursor = await db.execute(
                """
                SELECT 1 FROM categories
                WHERE lower(trim(name)) = lower(trim(?)) AND id != ?
                LIMIT 1
                """,
                (name, exclude_id),
            )
        return await cursor.fetchone() is not None
    finally:
        await db.close()


async def add_category(name: str) -> int:
    db = await get_db()
    try:
        cursor = await db.execute(
            "INSERT INTO categories(name, emoji) VALUES (?, ?)",
            (name, "📦"),
        )
        await db.commit()
        return cursor.lastrowid
    except aiosqlite.IntegrityError:
        await db.rollback()
        raise
    finally:
        await db.close()


async def rename_category(category_id: int, name: str) -> None:
    db = await get_db()
    try:
        await db.execute("UPDATE categories SET name = ? WHERE id = ?", (name, category_id))
        await db.commit()
    except aiosqlite.IntegrityError:
        await db.rollback()
        raise
    finally:
        await db.close()


async def delete_category(category_id: int) -> None:
    # Хотелки сознательно сохраняются: категория обнуляется, а не удаляются сами записи.
    db = await get_db()
    try:
        await db.execute("UPDATE wishes SET category_id = NULL WHERE category_id = ?", (category_id,))
        await db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        await db.commit()
    finally:
        await db.close()


async def add_wish(user_id: int, text: str, category_id: int) -> None:
    db = await get_db()
    try:
        await db.execute(
            "INSERT INTO wishes(text, category_id, user_id) VALUES (?, ?, ?)",
            (text, category_id, user_id),
        )
        await db.commit()
    finally:
        await db.close()


async def get_category(category_id: int) -> Optional[aiosqlite.Row]:
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, name, emoji FROM categories WHERE id = ?",
            (category_id,),
        )
        return await cursor.fetchone()
    finally:
        await db.close()


async def get_category_counts(user_id: int) -> list[aiosqlite.Row]:
    db = await get_db()
    try:
        cursor = await db.execute(
            """
            SELECT c.id, c.name, c.emoji, COUNT(w.id) AS wish_count
            FROM categories c
            LEFT JOIN wishes w ON w.category_id = c.id AND w.user_id = ?
            GROUP BY c.id, c.name, c.emoji
            ORDER BY c.id
            """,
            (user_id,),
        )
        rows = await cursor.fetchall()
        cursor = await db.execute(
            "SELECT COUNT(*) AS wish_count FROM wishes WHERE user_id = ? AND category_id IS NULL",
            (user_id,),
        )
        uncategorized = await cursor.fetchone()
        result = [dict(row) for row in rows]
        result.append({
            "id": 0,
            "name": "Без категории",
            "emoji": "🗂",
            "wish_count": uncategorized["wish_count"],
        })
        return result
    finally:
        await db.close()


async def get_wishes(user_id: int, category_id: Optional[int]) -> list[aiosqlite.Row]:
    db = await get_db()
    try:
        if category_id == 0:
            cursor = await db.execute(
                """
                SELECT id, text, created_at FROM wishes
                WHERE user_id = ? AND category_id IS NULL
                ORDER BY created_at DESC
                """,
                (user_id,),
            )
        else:
            cursor = await db.execute(
                """
                SELECT id, text, created_at FROM wishes
                WHERE user_id = ? AND category_id = ?
                ORDER BY created_at DESC
                """,
                (user_id, category_id),
            )
        return await cursor.fetchall()
    finally:
        await db.close()


async def delete_wish(wish_id: int, user_id: int) -> bool:
    db = await get_db()
    try:
        cursor = await db.execute(
            "DELETE FROM wishes WHERE id = ? AND user_id = ?",
            (wish_id, user_id),
        )
        await db.commit()
        return cursor.rowcount > 0
    finally:
        await db.close()
