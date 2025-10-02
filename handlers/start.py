from aiogram import types

from loader import dp
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, rereg_kb
from database import User

class Choose(StatesGroup):
    state0 = State()
    state1 = State()
    state2 = State()
    state3 = State()
    state4 = State()
    state5 = State()


@dp.message_handler(commands=['start'])
async def start_command(msg: types.Message):
    try:
        user = User.select().where(User.id == msg.from_user.id)[0]
        await msg.answer("Вы хотите перерегистрироваться или изменить данные?(свои данные можно просмотреть по команде /profile)", reply_markup=rereg_kb)
        await Choose.state0.set()
    except:
        await Choose.state1.set()
        await msg.answer(f'{msg.from_user.full_name}, добро пожаловать! Вы являетесь учеником или учителем?(Ответьте с помощью кнопок снизу)', reply_markup=Choose_kb)


@dp.message_handler(state=Choose.state0, text="Да")
async def process_start_command(msg: types.Message, state: FSMContext):
    await Choose.state1.set()
    await msg.answer(f'{msg.from_user.full_name}, добро пожаловать! Вы являетесь учеником или учителем?(Ответьте с помощью кнопок снизу)', reply_markup=Choose_kb)


@dp.message_handler(state=Choose.state0, text="Нет")
async def no_command(msg: types.Message, state: FSMContext):
    await state.finish()
    await msg.answer(f'Хорошо, приятного пользования ботом', reply_markup=ReplyKeyboardRemove())



@dp.message_handler(state=Choose.state1)
async def choose_h(msg: types.Message, state: FSMContext):
    if msg.text == "Ученик":
        try:
            some_user = User.select().where(User.id == msg.from_user.id)[0]
            some_user.status = "ученик"
            some_user.save()
        except:
            User.create(id=msg.from_user.id, subs=0, status='ученик', name="")
    else:
        try:
            some_user = User.select().where(User.id == msg.from_user.id)[0]
            some_user.status = "учитель"
            some_user.save()
        except:
            User.create(id=msg.from_user.id, subs=0, status='учитель', name="")
    await Choose.state2.set()
    await msg.answer('Теперь отправьте ваше ФИО', reply_markup=types.ReplyKeyboardRemove())


@dp.message_handler(state=Choose.state2)
async def choose_h2(msg: types.Message, state: FSMContext):
    some_user = User.select().where(User.id == msg.from_user.id)[0]
    some_user.name = msg.text
    some_user.save()
    await Choose.state3.set()
    await msg.answer('Теперь отправьте ваш класс, если он есть(Если нет, то отправьте соответствующее слово)', reply_markup=types.ReplyKeyboardRemove())





@dp.message_handler(state=Choose.state3)
async def choose_h3(msg: types.Message, state: FSMContext):
    some_user = User.select().where(User.id == msg.from_user.id)[0]
    some_user.clas = msg.text
    some_user.save()
    await state.finish()
    await msg.answer('регистрация прошла успешно', reply_markup=types.ReplyKeyboardRemove())
