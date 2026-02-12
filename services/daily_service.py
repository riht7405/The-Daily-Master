from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories import UserRepo, DailyRepo, TaskRepo, TransactionRepo
from services.streak_service import update_streak_and_bonus
from config import config

class DailyService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepo(session)
        self.daily_repo = DailyRepo(session)
        self.task_repo = TaskRepo(session)
        self.tx_repo = TransactionRepo(session)

    async def create_daily(self, telegram_id: int, task_descriptions: list):
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if not user:
            return None, "❌ Сначала зарегистрируйся через /start"

        today = date.today()
        existing = await self.daily_repo.get_by_user_and_date(user.id, today)
        if existing:
            return None, "❌ Дейлик на сегодня уже создан!"

        daily = await self.daily_repo.create(user.id, today)
        tasks = await self.task_repo.create_tasks(daily.id, task_descriptions)
        return daily, None

    async def get_today_daily(self, telegram_id: int):
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if not user:
            return None, None
        today = date.today()
        daily = await self.daily_repo.get_by_user_and_date(user.id, today)
        if not daily:
            return None, None
        tasks = await self.task_repo.get_by_daily_id(daily.id)
        return daily, tasks

    async def mark_tasks_done(self, telegram_id: int, task_indices: list):
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if not user:
            return None, "❌ Сначала зарегистрируйся."

        today = date.today()
        daily = await self.daily_repo.get_by_user_and_date(user.id, today)
        if not daily:
            return None, "❌ У тебя нет дейлика на сегодня. Создай через /daily"
        if daily.is_completed:
            return None, "❌ Дейлик уже завершён."

        tasks = await self.task_repo.get_by_daily_id(daily.id)
        awarded_xp = 0
        awarded_coins = 0
        completed_tasks = []

        for idx in task_indices:
            if 1 <= idx <= len(tasks):
                task = tasks[idx-1]
                if not task.is_done:
                    await self.task_repo.mark_done(task.id)
                    awarded_xp += config.BASE_XP_TASK
                    awarded_coins += config.BASE_COINS_TASK
                    completed_tasks.append(idx)
                    await self.tx_repo.create(user.id, 'XP', config.BASE_XP_TASK, f"Задача {idx}")
                    await self.tx_repo.create(user.id, 'coin', config.BASE_COINS_TASK, f"Задача {idx}")

        if not completed_tasks:
            return None, "✅ Выбранные задачи уже были выполнены."

        remaining = await self.task_repo.count_undone(daily.id)
        all_done = remaining == 0

        if all_done and not daily.is_completed:
            await self.daily_repo.mark_completed(daily.id)

            awarded_xp += config.BONUS_XP_FULL
            awarded_coins += config.BONUS_COINS_FULL
            await self.tx_repo.create(user.id, 'XP', config.BONUS_XP_FULL, "Бонус за полный дейлик")
            await self.tx_repo.create(user.id, 'coin', config.BONUS_COINS_FULL, "Бонус за полный дейлик")

            multiplier = await update_streak_and_bonus(self.session, user.id, today)
            if multiplier > 1.0:
                awarded_xp = int(awarded_xp * multiplier)
                awarded_coins = int(awarded_coins * multiplier)

        await self.user_repo.update_balance(user.id, awarded_xp, awarded_coins)

        return {
            "completed": completed_tasks,
            "xp": awarded_xp,
            "coins": awarded_coins,
            "all_done": all_done
        }, None

    async def finish_day_early(self, telegram_id: int):
        user = await self.user_repo.get_by_telegram_id(telegram_id)
        if not user:
            return None, "❌ Сначала зарегистрируйся."

        today = date.today()
        daily = await self.daily_repo.get_by_user_and_date(user.id, today)
        if not daily:
            return None, "❌ У тебя нет дейлика на сегодня."
        if daily.is_completed:
            return None, "✅ Дейлик уже завершён."

        await self.daily_repo.mark_completed(daily.id)
        return daily, None