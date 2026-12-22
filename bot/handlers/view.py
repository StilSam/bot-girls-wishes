from aiogram import F, Router
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database.models import delete_wish, ensure_user, get_category_counts, get_wishes


router = Router(name="view")


@router.message(F.text == "📋 Мои хотелки")
async def my_wishes(message: Message) -> None:
    await ensure_user(message.from_user.id, message.from_user.username)
    categories = await get_category_counts(message.from_user.id)
    await message.answer(
        "Выберите категорию:",
        reply_markup=__import__(
            "bot.keyboards.inline", fromlist=["categories_view_keyboard"]
        ).categories_view_keyboard(categories),
    )


@router.callback_query(F.data.startswith("view_category:"))
async def view_category(callback: CallbackQuery) -> None:
    category_id = int(callback.data.split(":", 1)[1])
    wishes = await get_wishes(callback.from_user.id, category_id)
    if not wishes:
        await callback.message.edit_text("В этой категории пока нет хотелок.")
        await callback.answer()
        return

    for wish in wishes:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(
                text="🗑 Удалить",
                callback_data=f"wish_delete:{wish['id']}",
            )
        ]])
        await callback.message.answer(
            f"{wish['text']}\nДобавлено: {wish['created_at']}",
            reply_markup=keyboard,
        )
    await callback.answer()


@router.callback_query(F.data.startswith("wish_delete:"))
async def delete_wish_confirm(callback: CallbackQuery) -> None:
    wish_id = int(callback.data.split(":", 1)[1])
    await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"wish_delete_yes:{wish_id}"),
            InlineKeyboardButton(text="❌ Нет", callback_data=f"wish_delete_no:{wish_id}"),
        ]]
    ))
    await callback.answer()


@router.callback_query(F.data.startswith("wish_delete_yes:"))
async def delete_wish_execute(callback: CallbackQuery) -> None:
    wish_id = int(callback.data.split(":", 1)[1])
    deleted = await delete_wish(wish_id, callback.from_user.id)
    if deleted:
        await callback.message.edit_text("🗑 Хотелка удалена.")
    else:
        await callback.answer("Хотелка не найдена.", show_alert=True)
    await callback.answer()


@router.callback_query(F.data.startswith("wish_delete_no:"))
async def delete_wish_cancel(callback: CallbackQuery) -> None:
    await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(
                text="🗑 Удалить",
                callback_data=f"wish_delete:{callback.data.split(':', 1)[1]}",
            )
        ]]
    ))
    await callback.answer("Удаление отменено.")
