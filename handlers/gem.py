from filters.teacher_f import IsTeacher
from keyboards import exit_kb
from loader import dp
from aiogram import types
from database import User
from filters.subs import HaveSubs
import openai
from config import client
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from aiogram.types import ReplyKeyboardRemove

class Gem(StatesGroup):
    state1 = State()


@dp.message_handler(IsTeacher(), commands=['generate_edu_material'])
async def command_help(msg: types.Message):
    await msg.answer("Отправьте тему", reply_markup=exit_kb)
    await Gem.state1.set()



@dp.message_handler(state=Gem.state1)
async def command_help(msg: types.Message, state: FSMContext):
    m = await msg.answer('Подождите, запрос обрабатывается...')
    args = msg.text
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system",
             "content": "Создай учебный материал на русском языке для школьников по теме, которую отправит пользователь. Используй только те символы, которые поддерживает мессенджер телеграм, не выделяй текст."},
            {"role": "user", "content": args}
        ],
    )
    response_text = response.choices[0].message.content
    await m.delete()
    await state.finish()
    await msg.answer(f'{response_text}', reply_markup=ReplyKeyboardRemove())