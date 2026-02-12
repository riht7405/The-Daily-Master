from functools import wraps
from aiogram.types import Message
from config import config

def restricted(func):
    @wraps(func)
    async def wrapper(message: Message, *args, **kwargs):
        if config.ALLOWED_CHAT_ID and message.chat.id != config.ALLOWED_CHAT_ID:
            return  # ignore messages from other chats
        return await func(message, *args, **kwargs)
    return wrapper

def admin_only(func):
    @wraps(func)
    async def wrapper(message: Message, *args, **kwargs):
        if message.from_user.id not in config.ADMIN_IDS:
            await message.answer("⛔ Эта команда только для администратора.")
            return
        return await func(message, *args, **kwargs)
    return wrapper