import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand
from config import config
from database.engine import engine
from database.models import Base
from handlers import start, profile, daily, rating, wishes, admin
from scheduler.tasks import setup_scheduler
from utils.helpers import get_db

# logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/bot.log"),
        logging.StreamHandler()
    ]
)

async def on_startup():
    # Create tables if not exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Set bot commands
    commands = [
        BotCommand(command="start", description="Начать"),
        BotCommand(command="profile", description="Мой профиль"),
        BotCommand(command="daily", description="Создать дейлик"),
        BotCommand(command="mydaily", description="Мой дейлик"),
        BotCommand(command="done", description="Отметить задачи"),
        BotCommand(command="finish", description="Завершить день"),
        BotCommand(command="rating", description="Топ-10"),
        BotCommand(command="wishes", description="Желания"),
        BotCommand(command="buy", description="Купить желание"),
    ]
    if config.ADMIN_IDS:
        admin_commands = [
            BotCommand(command="addwish", description="Добавить желание"),
            BotCommand(command="delwish", description="Удалить желание"),
            BotCommand(command="setbalance", description="Установить баланс"),
            BotCommand(command="addxp", description="Добавить опыт"),
            BotCommand(command="resetrating", description="Сброс рейтинга"),
            BotCommand(command="export", description="Экспорт данных"),
        ]
        commands.extend(admin_commands)

    await bot.set_my_commands(commands)

async def main():
    global bot, dp
    bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    # Include routers
    dp.include_router(start.router)
    dp.include_router(profile.router)
    dp.include_router(daily.router)
    dp.include_router(rating.router)
    dp.include_router(wishes.router)
    dp.include_router(admin.router)

    # Inject session dependency
    dp.dependencies = {AsyncSession: get_db}

    # Startup
    dp.startup.register(on_startup)

    # Scheduler
    setup_scheduler()

    # Start polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())