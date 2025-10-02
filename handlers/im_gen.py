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


class Img(StatesGroup):
    state1 = State()


@dp.message_handler(commands=['image'])
async def command_help(msg: types.Message):
    await msg.answer("Отправьте описание картинки", reply_markup=exit_kb)
    await Img.state1.set()


@dp.message_handler(state=Img.state1)
async def command_help(msg: types.Message, state: FSMContext):
    m = await msg.answer('Подождите, запрос обрабатывается...')
    args = msg.text
    response = client.images.generate(
        model="dall-e-3",
        prompt=args,
        n=1,
        size="1024x1024"
    )
    image_url = response.data[0].url
    await msg.answer_photo(image_url)
    await m.delete()
    await state.finish()
    await msg.answer(f'изображение готово', reply_markup=ReplyKeyboardRemove())