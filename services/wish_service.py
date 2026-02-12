from sqlalchemy.ext.asyncio import AsyncSession
from database.repositories import WishRepo, UserRepo, TransactionRepo

class WishService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.wish_repo = WishRepo(session)
        self.user_repo = UserRepo(session)
        self.tx_repo = TransactionRepo(session)

    async def add_wish(self, title: str, price: int):
        wish = await self.wish_repo.create(title, price)
        return wish

    async def list_wishes(self):
        return await self.wish_repo.get_active()

    async def buy_wish(self, wish_id: int, buyer_telegram_id: int):
        wish = await self.wish_repo.get_by_id(wish_id)
        if not wish or not wish.is_active:
            return None, "❌ Желание не найдено или уже куплено."

        buyer = await self.user_repo.get_by_telegram_id(buyer_telegram_id)
        if not buyer:
            return None, "❌ Вы не зарегистрированы."

        if buyer.coins < wish.price:
            return None, f"❌ Недостаточно монет. Нужно {wish.price}, у вас {buyer.coins}."

        # Списываем монеты
        await self.user_repo.update_balance(buyer.id, coins_delta=-wish.price)
        await self.tx_repo.create(buyer.id, 'coin', -wish.price, f"Покупка желания: {wish.title}")

        # Помечаем как купленное
        await self.wish_repo.purchase(wish.id, buyer.id)

        return wish, None

    async def delete_wish(self, wish_id: int):
        wish = await self.wish_repo.get_by_id(wish_id)
        if not wish:
            return None, "❌ Желание не найдено."
        await self.wish_repo.delete(wish_id)
        return wish, None