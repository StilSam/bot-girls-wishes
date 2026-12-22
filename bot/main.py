import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import ErrorEvent

from bot.config import BOT_TOKEN
from bot.database.db import init_db
from bot.handlers import categories, start, view, wishes


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


async def main() -> None:
    await init_db()
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(wishes.router)
    dp.include_router(categories.router)
    dp.include_router(view.router)

    @dp.error()
    async def global_error_handler(event: ErrorEvent) -> None:
        logging.exception(
            "Глобальная ошибка обработчика",
            exc_info=event.exception,
        )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
