from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database.engine import AsyncSessionLocal
from database.repositories import UserRepo
from services.rating_service import calculate_level
from utils.decorators import restricted

router = Router()

@router.message(Command("profile"))
@restricted
async def cmd_profile(message: Message):
    async with AsyncSessionLocal() as session:
        user_repo = UserRepo(session)
        user = await user_repo.get_by_telegram_id(message.from_user.id)
        if not user:
            await message.answer("❌ Ты не зарегистрирован. Напиши /start")
            return

        level = calculate_level(user.xp)
        next_level_xp = 100 * ((level + 1) ** 2)
        progress = user.xp - (100 * (level ** 2)) if level > 0 else user.xp
        total_needed = next_level_xp - (100 * (level ** 2))

        text = (
            f"📋 Профиль {user.username}\n"
            f"━━━━━━━━━━━━━━\n"
            f"✨ XP: {user.xp}\n"
            f"🪙 Монеты: {user.coins}\n"
            f"📊 Уровень: {level}\n"
            f"📈 До след. уровня: {next_level_xp - user.xp} XP\n"
            f"🔥 Серия: {user.daily_streak} дней"
        )
        await message.answer(text)