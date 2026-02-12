from sqlalchemy import select, and_, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func
from datetime import date, datetime
from typing import List, Optional
from .models import User, Daily, Task, Wish, Transaction

class UserRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        stmt = select(User).where(User.telegram_id == telegram_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, telegram_id: int, username: str) -> User:
        user = User(telegram_id=telegram_id, username=username)
        self.session.add(user)
        await self.session.commit()
        return user

    async def update_balance(self, user_id: int, xp_delta: int = 0, coins_delta: int = 0):
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(
                xp=User.xp + xp_delta,
                coins=User.coins + coins_delta
            )
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def set_balance(self, user_id: int, xp: int = None, coins: int = None):
        values = {}
        if xp is not None:
            values["xp"] = xp
        if coins is not None:
            values["coins"] = coins
        if values:
            stmt = update(User).where(User.id == user_id).values(**values)
            await self.session.execute(stmt)
            await self.session.commit()

    async def reset_all_ratings(self):
        stmt = update(User).values(xp=0, coins=0, daily_streak=0, last_daily_date=None)
        await self.session.execute(stmt)
        await self.session.commit()

    async def get_top_users(self, limit: int = 10) -> List[User]:
        stmt = select(User).order_by(User.xp.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def update_streak(self, user_id: int, streak: int, last_date: date):
        stmt = (
            update(User)
            .where(User.id == user_id)
            .values(daily_streak=streak, last_daily_date=last_date)
        )
        await self.session.execute(stmt)
        await self.session.commit()

class DailyRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_user_and_date(self, user_id: int, date: date) -> Optional[Daily]:
        stmt = select(Daily).where(
            and_(Daily.user_id == user_id, Daily.date == date)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, user_id: int, date: date) -> Daily:
        daily = Daily(user_id=user_id, date=date)
        self.session.add(daily)
        await self.session.commit()
        return daily

    async def mark_completed(self, daily_id: int):
        stmt = (
            update(Daily)
            .where(Daily.id == daily_id)
            .values(is_completed=True, completed_at=datetime.utcnow())
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def close_unfinished(self, date: date):
        """Mark all dailies not completed on given date as completed (no bonus)."""
        stmt = (
            update(Daily)
            .where(and_(Daily.date == date, Daily.is_completed == False))
            .values(is_completed=True, completed_at=datetime.utcnow())
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def reset_daily_flag(self):
        """No need – we just check by date. Kept for clarity."""
        pass

class TaskRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_tasks(self, daily_id: int, descriptions: List[str]) -> List[Task]:
        tasks = [Task(daily_id=daily_id, description=desc.strip()) for desc in descriptions if desc.strip()]
        self.session.add_all(tasks)
        await self.session.commit()
        return tasks

    async def get_by_daily_id(self, daily_id: int) -> List[Task]:
        stmt = select(Task).where(Task.daily_id == daily_id).order_by(Task.id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def mark_done(self, task_id: int):
        stmt = (
            update(Task)
            .where(Task.id == task_id)
            .values(is_done=True, done_at=datetime.utcnow())
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def count_undone(self, daily_id: int) -> int:
        stmt = select(func.count()).where(
            and_(Task.daily_id == daily_id, Task.is_done == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar()

class WishRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, title: str, price: int) -> Wish:
        wish = Wish(title=title, price=price)
        self.session.add(wish)
        await self.session.commit()
        return wish

    async def get_active(self) -> List[Wish]:
        stmt = select(Wish).where(Wish.is_active == True).order_by(Wish.id)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_id(self, wish_id: int) -> Optional[Wish]:
        stmt = select(Wish).where(Wish.id == wish_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def purchase(self, wish_id: int, buyer_id: int):
        stmt = (
            update(Wish)
            .where(Wish.id == wish_id)
            .values(buyer_id=buyer_id, purchased_at=datetime.utcnow(), is_active=False)
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def delete(self, wish_id: int):
        stmt = delete(Wish).where(Wish.id == wish_id)
        await self.session.execute(stmt)
        await self.session.commit()

class TransactionRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, type: str, amount: int, reason: str):
        tx = Transaction(user_id=user_id, type=type, amount=amount, reason=reason)
        self.session.add(tx)
        await self.session.commit()