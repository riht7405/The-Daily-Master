from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date, timedelta

from database.repositories import UserRepo
from database.models import User
from config import config

async def update_streak_and_bonus(session: AsyncSession, user_id: int, today: date) -> float:
    """Update streak and return bonus multiplier."""
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    user = result.scalar_one()

    yesterday = today - timedelta(days=1)

    if user.last_daily_date == yesterday:
        new_streak = user.daily_streak + 1
    else:
        new_streak = 1

    user_repo = UserRepo(session)
    await user_repo.update_streak(user.id, new_streak, today)

    bonus_percent = min(new_streak * config.STREAK_BONUS_PER_DAY, config.STREAK_BONUS_MAX)
    multiplier = 1.0 + bonus_percent / 100.0
    return multiplier