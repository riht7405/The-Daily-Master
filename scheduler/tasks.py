from datetime import date
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

from database.engine import AsyncSessionLocal
from database.repositories import DailyRepo
from config import config

scheduler = AsyncIOScheduler(timezone=pytz.timezone(config.TIMEZONE))

async def close_unfinished_dailies():
    """Close all unfinished dailies for today."""
    target_date = date.today()
    async with AsyncSessionLocal() as session:
        repo = DailyRepo(session)
        await repo.close_unfinished(target_date)
        await session.commit()

def setup_scheduler():
    scheduler.add_job(
        close_unfinished_dailies,
        CronTrigger(hour=23, minute=59, timezone=pytz.timezone(config.TIMEZONE)),
        id="close_dailies"
    )
    scheduler.start()