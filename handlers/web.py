from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.types.web_app_info import WebAppInfo
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb, red_kb
from database import User, Test, Testtrain, Reduce
import openai
from config import client
import asyncio

@dp.message_handler(commands="web")
async def red_handler(msg: types.Message, state: FSMContext):
    web_kb = InlineKeyboardMarkup()
    web_kb.add(InlineKeyboardButton("Начать", web_app=WebAppInfo(url='https://www.youtube.com/')))
    await msg.answer("Вы отменили действие", reply_markup=web_kb)