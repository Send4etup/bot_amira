from database import User
from aiogram.dispatcher.filters import BoundFilter
from aiogram.types.message import Message


class IsTeacher(BoundFilter):
    async def check(self, msg: Message):
        user = User.select().where(User.id == msg.from_user.id)[0]
        if user.status != "учитель":
            await msg.answer('Только для учителей')
        return user.status == "учитель"