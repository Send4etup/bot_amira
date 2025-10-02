from aiogram import types

from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb
from database import User
from config import TOKEN

@dp.message_handler(content_types=types.ContentTypes.DOCUMENT)
async def command_exp(msg: types.Message):
    file = await msg.document.get_file()
    path = file.file_path

    await msg.answer(bot.get_file_url(path))