import asyncio
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, ADMIN_ID
from handlers.quiz import router

async def main():
    bot = Bot(token=BOT_TOKEN)
    bot.admin_id = ADMIN_ID

    dp = Dispatcher()
    dp.include_router(router)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())