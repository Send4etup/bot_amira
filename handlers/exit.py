from aiogram import types

from loader import dp
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb
from database import User
from database import User, Test

class Ex(StatesGroup):
    state1 = State()
    state2 = State()


@dp.message_handler(text="Отмена", state='*')
async def exit_handler(msg: types.Message, state: FSMContext):
    try:
        id = await state.get_data()
        id = id["id"]
        s = Test.select().where(Test.id == id)[0]
        s.delete_instance()
    except:
        pass
    await state.finish()
    await msg.answer('вы отменили действие', reply_markup=ReplyKeyboardRemove())

