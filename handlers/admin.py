import csv
from io import StringIO
from aiogram import Router
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import Command
from sqlalchemy import select

from database.engine import AsyncSessionLocal
from database.models import User
from database.repositories import UserRepo
from utils.decorators import admin_only, restricted

router = Router()

@router.message(Command("setbalance"))
@admin_only
@restricted
async def cmd_setbalance(message: Message):
    args = message.text.split()
    if len(args) != 3:
        await message.answer("❌ Используй: /setbalance @username сумма")
        return

    mention = args[1]
    if not mention.startswith('@'):
        await message.answer("❌ Укажи пользователя через @")
        return

    username = mention[1:]
    try:
        amount = int(args[2])
    except ValueError:
        await message.answer("❌ Сумма должна быть числом.")
        return

    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.username == username)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        if not user:
            await message.answer("❌ Пользователь не найден.")
            return

        user_repo = UserRepo(session)
        await user_repo.set_balance(user.id, coins=amount)
        await message.answer(f"💰 Баланс пользователя {username} установлен на {amount} монет.")


@router.message(Command("addxp"))
@admin_only
@restricted
async def cmd_addxp(message: Message):
    args = message.text.split()
    if len(args) != 3:
        await message.answer("❌ Используй: /addxp @username XP")
        return

    mention = args[1]
    if not mention.startswith('@'):
        await message.answer("❌ Укажи пользователя через @")
        return

    username = mention[1:]
    try:
        xp = int(args[2])
    except ValueError:
        await message.answer("❌ XP должно быть числом.")
        return

    async with AsyncSessionLocal() as session:
        stmt = select(User).where(User.username == username)
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()
        if not user:
            await message.answer("❌ Пользователь не найден.")
            return

        user_repo = UserRepo(session)
        await user_repo.update_balance(user.id, xp_delta=xp)
        await message.answer(f"✨ Пользователю {username} добавлено {xp} XP.")


@router.message(Command("resetrating"))
@admin_only
@restricted
async def cmd_resetrating(message: Message):
    async with AsyncSessionLocal() as session:
        user_repo = UserRepo(session)
        await user_repo.reset_all_ratings()
        await message.answer("♻️ Рейтинг и балансы всех пользователей сброшены.")


@router.message(Command("export"))
@admin_only
@restricted
async def cmd_export(message: Message):
    async with AsyncSessionLocal() as session:
        users = await session.execute(select(User))
        users = users.scalars().all()

        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Telegram ID", "Username", "XP", "Coins", "Streak", "Last Daily"])
        for u in users:
            writer.writerow([u.id, u.telegram_id, u.username, u.xp, u.coins, u.daily_streak, u.last_daily_date])

        csv_bytes = output.getvalue().encode('utf-8')
        file = BufferedInputFile(csv_bytes, filename="users_export.csv")
        await message.answer_document(file, caption="📊 Экспорт пользователей")