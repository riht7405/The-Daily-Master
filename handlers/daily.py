from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database.engine import AsyncSessionLocal
from services.daily_service import DailyService
from utils.decorators import restricted

router = Router()

@router.message(Command("daily"))
@restricted
async def cmd_daily(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("❌ Укажи задачи через точку с запятой.\nПример: /daily Позвонить; Отчёт")
        return

    tasks_text = args[1]
    tasks = [t.strip() for t in tasks_text.split(';') if t.strip()]
    if not tasks:
        await message.answer("❌ Список задач пуст.")
        return

    async with AsyncSessionLocal() as session:
        service = DailyService(session)
        daily, error = await service.create_daily(message.from_user.id, tasks)
        if error:
            await message.answer(error)
            return

        task_list = "\n".join(f"{i+1}. {t.description}" for i, t in enumerate(daily.tasks))
        await message.answer(
            f"✅ Дейлик на сегодня создан!\n\n{task_list}\n\n"
            f"Отмечай выполнение: /done 1 2"
        )


@router.message(Command("mydaily"))
@restricted
async def cmd_mydaily(message: Message):
    async with AsyncSessionLocal() as session:
        service = DailyService(session)
        daily, tasks = await service.get_today_daily(message.from_user.id)
        if not daily:
            await message.answer("❌ У тебя нет дейлика на сегодня.")
            return

        status = "✅ Завершён" if daily.is_completed else "⏳ В работе"
        lines = []
        for i, t in enumerate(tasks, 1):
            check = "✅" if t.is_done else "⭕"
            lines.append(f"{check} {i}. {t.description}")

        text = f"📋 Твой дейлик на {daily.date}\n{status}\n\n" + "\n".join(lines)
        await message.answer(text)


@router.message(Command("done"))
@restricted
async def cmd_done(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("✅ Укажи номера задач: /done 1 3")
        return

    indices = []
    for token in args[1:]:
        if token.isdigit():
            indices.append(int(token))
    if not indices:
        await message.answer("❌ Неверный формат. Используй /done 1 2")
        return

    async with AsyncSessionLocal() as session:
        service = DailyService(session)
        result, error = await service.mark_tasks_done(message.from_user.id, indices)
        if error:
            await message.answer(error)
            return

        completed_str = ", ".join(map(str, result["completed"]))
        text = (
            f"✅ Задачи {completed_str} выполнены!\n"
            f"➕ +{result['xp']} XP, +{result['coins']} монет"
        )
        if result.get("all_done"):
            text += "\n🎉 Все задачи на сегодня выполнены! Отличная работа!"
        await message.answer(text)


@router.message(Command("finish"))
@restricted
async def cmd_finish(message: Message):
    async with AsyncSessionLocal() as session:
        service = DailyService(session)
        daily, error = await service.finish_day_early(message.from_user.id)
        if error:
            await message.answer(error)
            return
        await message.answer("🏁 Дейлик завершён досрочно. Невыполненные задачи не принесут награды.")