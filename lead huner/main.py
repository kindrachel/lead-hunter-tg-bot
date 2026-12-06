import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import load_botconfig
from database import init_db
from handlers import register_all_handlers
import userbot

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

async def main():
    logger.info("🚀 Запуск системы поиска лидов...")
    config = load_botconfig()

    # 1. Инициализация БД
    init_db()
    logger.info("✅ БД инициализирована")

    # 2. Инициализация Aiogram бота
    bot = Bot(token=config.token)
    dp = Dispatcher(storage=MemoryStorage())
    register_all_handlers(dp)

    # Передаем объект бота в юзербота для отправки уведомлений
    userbot.notifier_bot = bot

    # 3. Запускаем юзербота (Pyrogram) и поллинг бота параллельно
    logger.info("📡 Запускаю юзербота для прослушки чатов...")
    await userbot.app.start()
    logger.info("✅ Юзербот успешно авторизован и слушает чаты!")

    try:
        logger.info("🎉 Бот управления готов к работе!")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        logger.info("🛑 Останавливаю юзербота...")
        await userbot.app.stop()
        await bot.session.close()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⚠️ Система остановлена пользователем")
