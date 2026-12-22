from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

from bot.database.models import ensure_user


router = Router(name="start")


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(text="📋 Мои хотелки"),
            KeyboardButton(text="⚙️ Управление категориями"),
        ]],
        resize_keyboard=True,
    )


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await ensure_user(message.from_user.id, message.from_user.username)
    await message.answer(
        "Привет! Отправь хотелку текстом, а я помогу сохранить её в категорию.",
        reply_markup=main_menu(),
    )
