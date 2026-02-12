from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart

from database.engine import AsyncSessionLocal
from database.repositories import UserRepo
from utils.decorators import restricted

router = Router()

@router.message(CommandStart())
@restricted
async def cmd_start(message: Message):
    async with AsyncSessionLocal() as session:
        user_repo = UserRepo(session)
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if user:
            await message.answer(
                f"👋 С возвращением, {user.username or 'друг'}!\n"
                f"Твой профиль: /profile"
            )
        else:
            username = message.from_user.username or f"user_{message.from_user.id}"
            await user_repo.create(message.from_user.id, username)
            await message.answer(
                "✅ Регистрация успешна!\n"
                "Теперь ты можешь создавать дейлик: /daily задача1; задача2"
            )