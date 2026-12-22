import logging

from aiogram import F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.database.models import add_wish, ensure_user, get_categories, get_category
from bot.keyboards.inline import main_category_keyboard
from bot.states.states import WishStates


router = Router(name="wishes")


@router.message(WishStates.choosing_category)
async def wish_while_choosing(message: Message) -> None:
    await message.answer("Сначала выберите категорию inline-кнопкой или нажмите «❌ Отмена».")


@router.message(
    StateFilter(None),
    F.text & ~F.text.in_({"📋 Мои хотелки", "⚙️ Управление категориями", "/start"}),
)
async def new_wish(message: Message, state: FSMContext) -> None:
    try:
        text = (message.text or "").strip()
        if not 1 <= len(text) <= 500:
            await message.answer("Хотелка должна содержать от 1 до 500 символов.")
            return
        await ensure_user(message.from_user.id, message.from_user.username)
        categories = await get_categories()
        if not categories:
            await message.answer("Категории не найдены.")
            return
        await state.set_state(WishStates.choosing_category)
        await state.update_data(wish_text=text)
        await message.answer(
            "Выберите категорию для хотелки:",
            reply_markup=main_category_keyboard(categories),
        )
    except Exception:
        logging.exception("Ошибка создания хотелки для пользователя %s", message.from_user.id)
        await message.answer("Не удалось обработать хотелку. Попробуйте ещё раз.")


@router.callback_query(WishStates.choosing_category, F.data.startswith("wish_category:"))
async def save_wish(callback: CallbackQuery, state: FSMContext) -> None:
    try:
        category_id = int(callback.data.split(":", 1)[1])
        category = await get_category(category_id)
        if category is None:
            await callback.answer("Категория не найдена.", show_alert=True)
            return
        data = await state.get_data()
        text = data.get("wish_text")
        if not text:
            await callback.answer("Текст хотелки не найден.", show_alert=True)
            await state.clear()
            return
        await add_wish(callback.from_user.id, text, category_id)
        await state.clear()
        await callback.message.edit_reply_markup(reply_markup=None)
        await callback.answer("Хотелка сохранена.")
        await callback.message.answer(
            f'✅ Сохранено в "{category["emoji"] or ""} {category["name"]}"'
        )
    except Exception:
        logging.exception("Ошибка сохранения хотелки")
        await callback.answer("Не удалось сохранить хотелку.", show_alert=True)


@router.callback_query(WishStates.choosing_category, F.data == "wish_cancel")
async def cancel_wish(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Отменено.")
    await callback.message.answer("Создание хотелки отменено.")
