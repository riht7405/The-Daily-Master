import math
from database.repositories import UserRepo

def calculate_level(xp: int) -> int:
    return int(math.sqrt(xp / 100)) if xp >= 100 else 1  # level 1 for <100 XP

async def get_rating_list(user_repo: UserRepo, limit: int = 10):
    users = await user_repo.get_top_users(limit)
    result = []
    for idx, user in enumerate(users, 1):
        level = calculate_level(user.xp)
        result.append((idx, user.username or f"id{user.telegram_id}", user.xp, level))
    return result