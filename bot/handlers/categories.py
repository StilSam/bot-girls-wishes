import logging

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
import aiosqlite

from bot.database.models import (
    add_category,
    category_name_exists,
    delete_category,
    get_categories,
    rename_category,
)
from bot.keyboards.inline import (
    cancel_keyboard,
    categories_action_keyboard,
    category_management_keyboard,
    confirm_category_delete,
)
from bot.states.states import CategoryStates


router = Router(name="categories")


@router.message(F.text == "⚙️ Управление категориями")
async def manage_categories(message: Message) -> None:
    await message.answer(
        "Управление категориями:",
        reply_markup=category_management_keyboard(),
    )


@router.callback_query(F.data == "category_add")
async def add_category_start(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(CategoryStates.adding_name)
    await callback.message.answer(
        "Введите название новой категории (2–50 символов):",
        reply_markup=cancel_keyboard("category_cancel"),
    )
    await callback.answer()


@router.message(CategoryStates.adding_name)
async def add_category_finish(message: Message, state: FSMContext) -> None:
    try:
        name = (message.text or "").strip()
        if not 2 <= len(name) <= 50:
            await message.answer("Название должно содержать от 2 до 50 символов.")
            return
        if await category_name_exists(name):
            await message.answer("Категория с таким названием уже существует.")
            return
        await add_category(name)
        await state.clear()
        await message.answer(f"✅ Категория «{name}» добавлена.")
    except Exception:
        logging.exception("Ошибка добавления категории")
        await message.answer("Не удалось добавить категорию.")


@router.callback_query(F.data == "category_rename_list")
async def rename_list(callback: CallbackQuery) -> None:
    categories = await get_categories()
    await callback.message.edit_text(
        "Выберите категорию для переименования:",
        reply_markup=categories_action_keyboard(categories, "category_rename"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("category_rename:"))
async def rename_start(callback: CallbackQuery, state: FSMContext) -> None:
    category_id = int(callback.data.split(":", 1)[1])
    await state.set_state(CategoryStates.renaming_name)
    await state.update_data(category_id=category_id)
    await callback.message.answer(
        "Введите новое название категории (2–50 символов):",
        reply_markup=cancel_keyboard("category_cancel"),
    )
    await callback.answer()


@router.message(CategoryStates.renaming_name)
async def rename_finish(message: Message, state: FSMContext) -> None:
    try:
        data = await state.get_data()
        category_id = data["category_id"]
        name = (message.text or "").strip()
        if not 2 <= len(name) <= 50:
            await message.answer("Название должно содержать от 2 до 50 символов.")
            return
        if await category_name_exists(name, category_id):
            await message.answer("Категория с таким названием уже существует.")
            return
        await rename_category(category_id, name)
        await state.clear()
        await message.answer(f"✅ Категория переименована в «{name}».")
    except Exception:
        logging.exception("Ошибка переименования категории")
        await message.answer("Не удалось переименовать категорию.")


@router.callback_query(F.data == "category_delete_list")
async def delete_list(callback: CallbackQuery) -> None:
    categories = await get_categories()
    await callback.message.edit_text(
        "Выберите категорию для удаления:",
        reply_markup=categories_action_keyboard(categories, "category_delete"),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("category_delete:"))
async def delete_confirm(callback: CallbackQuery) -> None:
    category_id = int(callback.data.split(":", 1)[1])
    await callback.message.edit_text(
        "Удалить категорию? Хотелки будут сохранены и перемещены в «Без категории».",
        reply_markup=confirm_category_delete(category_id),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("category_delete_yes:"))
async def delete_execute(callback: CallbackQuery) -> None:
    try:
        category_id = int(callback.data.split(":", 1)[1])
        await delete_category(category_id)
        await callback.message.edit_text("✅ Категория удалена. Хотелки перемещены в «Без категории».")
        await callback.answer()
    except Exception:
        logging.exception("Ошибка удаления категории")
        await callback.answer("Не удалось удалить категорию.", show_alert=True)


@router.callback_query(F.data == "category_cancel")
async def category_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.answer("Отменено.")
    await callback.message.answer("Действие отменено.")
