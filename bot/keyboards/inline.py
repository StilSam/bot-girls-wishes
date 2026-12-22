from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def cancel_keyboard(cancel_callback: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="❌ Отмена", callback_data=cancel_callback)
    ]])


def main_category_keyboard(categories) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(
            text=f"{row['emoji'] or '📦'} {row['name']}",
            callback_data=f"wish_category:{row['id']}",
        )]
        for row in categories
    ]
    buttons.append([InlineKeyboardButton(text="❌ Отмена", callback_data="wish_cancel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def category_management_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить категорию", callback_data="category_add")],
        [InlineKeyboardButton(text="✏️ Переименовать", callback_data="category_rename_list")],
        [InlineKeyboardButton(text="🗑 Удалить", callback_data="category_delete_list")],
    ])


def categories_action_keyboard(categories, prefix: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text=f"{row['emoji'] or '📦'} {row['name']}",
            callback_data=f"{prefix}:{row['id']}",
        )]
        for row in categories
    ]
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data="category_cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_category_delete(category_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"category_delete_yes:{category_id}"),
            InlineKeyboardButton(text="❌ Нет", callback_data="category_cancel"),
        ]
    ])


def categories_view_keyboard(categories) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text=f"{row['emoji'] or '📦'} {row['name']} ({row['wish_count']})",
            callback_data=f"view_category:{row['id']}",
        )]
        for row in categories
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)
