from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database.engine import AsyncSessionLocal
from database.repositories import UserRepo
from services.rating_service import get_rating_list
from utils.decorators import restricted

router = Router()

@router.message(Command("rating"))
@restricted
async def cmd_rating(message: Message):
    async with AsyncSessionLocal() as session:
        user_repo = UserRepo(session)
        top = await get_rating_list(user_repo)
        if not top:
            await message.answer("Рейтинг пока пуст.")
            return

        lines = ["🏆 Топ‑10 по опыту:\n"]
        for idx, name, xp, level in top:
            lines.append(f"{idx}. {name} – Ур. {level} (✨ {xp} XP)")
        await message.answer("\n".join(lines))