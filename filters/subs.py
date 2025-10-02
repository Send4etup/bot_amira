from database import User
from aiogram.dispatcher.filters import BoundFilter
from aiogram.types.message import Message


class HaveSubs(BoundFilter):
    async def check(self, msg: Message):
        user = User.select().where(User.id == msg.from_user.id)[0]
        if user.subs == 0:
            await msg.answer('У вас нет подписки')
        return user.subs > 0