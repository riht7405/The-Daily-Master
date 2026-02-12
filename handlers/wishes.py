from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from database.engine import AsyncSessionLocal
from services.wish_service import WishService
from utils.decorators import restricted, admin_only

router = Router()

@router.message(Command("wishes"))
@restricted
async def cmd_wishes(message: Message):
    async with AsyncSessionLocal() as session:
        service = WishService(session)
        wishes = await service.list_wishes()
        if not wishes:
            await message.answer("🎁 Список желаний пуст.")
            return

        lines = ["🛒 Доступные желания:"]
        for w in wishes:
            lines.append(f"{w.id}. {w.title} – {w.price} 🪙")
        await message.answer("\n".join(lines))


@router.message(Command("buy"))
@restricted
async def cmd_buy(message: Message):
    args = message.text.split()
    if len(args) != 2 or not args[1].isdigit():
        await message.answer("❌ Используй: /buy ID_желания")
        return

    wish_id = int(args[1])
    async with AsyncSessionLocal() as session:
        service = WishService(session)
        wish, error = await service.buy_wish(wish_id, message.from_user.id)
        if error:
            await message.answer(error)
            return

        await message.answer(
            f"🎉 Поздравляем! Ты приобрёл «{wish.title}» за {wish.price} 🪙\n"
            f"Договорись с админом о получении."
        )


@router.message(Command("addwish"))
@admin_only
@restricted
async def cmd_addwish(message: Message):
    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.answer("❌ Используй: /addwish Название цена")
        return

    title = args[1]
    try:
        price = int(args[2])
    except ValueError:
        await message.answer("❌ Цена должна быть числом.")
        return

    async with AsyncSessionLocal() as session:
        service = WishService(session)
        wish = await service.add_wish(title, price)
        await message.answer(f"✅ Желание «{wish.title}» добавлено, цена {wish.price} 🪙")


@router.message(Command("delwish"))
@admin_only
@restricted
async def cmd_delwish(message: Message):
    args = message.text.split()
    if len(args) != 2 or not args[1].isdigit():
        await message.answer("❌ Используй: /delwish ID")
        return

    wish_id = int(args[1])
    async with AsyncSessionLocal() as session:
        service = WishService(session)
        wish, error = await service.delete_wish(wish_id)
        if error:
            await message.answer(error)
            return

        await message.answer(f"🗑 Желание «{wish.title}» удалено.")