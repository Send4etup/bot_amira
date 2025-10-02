from aiogram import types

from loader import dp
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb
from database import User, Test, Testdone
import openai
from config import client

class Test_done(StatesGroup):
    state1 = State()
    state2 = State()
    state3 = State()
    state4 = State()

@dp.message_handler(text="Отмена", state=[Test_done.state1, Test_done.state2, Test_done.state3, Test_done.state4])
async def exit_handler(msg: types.Message, state: FSMContext):
    try:
        id = await state.get_data()
        u_id = id["u_id"]
        id = id["id"]
        s = Testdone.select().where(Testdone.id == id, Testdone.u_id == u_id)[0]
        s.delete_instance()
    except:
        pass
    await state.finish()
    await msg.answer('вы отменили действие', reply_markup=ReplyKeyboardRemove())

@dp.message_handler(commands=['solving_tasks'])
async def solve_task_command(msg: types.Message):
    await Test_done.state1.set()
    await msg.answer('Введите id работы, составленной учителем', reply_markup=exit_kb)

@dp.message_handler(state=Test_done.state1)
async def id_h(msg: types.Message, state: FSMContext):
    try:
        test0 = Test.select().where(Test.id == int(msg.text))[0]
        if Testdone.select().where(Testdone.id == msg.text, Testdone.u_id == msg.from_user.id):
            await msg.answer("вы уже проходили эту работу")
            await state.finish()
            return
        r = 0
        if test0.type != "тест":
            r = -1
        t1 = Testdone.create(id=int(msg.text), u_id=msg.from_user.id, answer="Ответы ученика", slist=test0.test, result=r, max=0)
        t1.save()
        if test0.type == "тест":
            await Test_done.state2.set()
        elif test0.type == "самостоятельная":
            await Test_done.state3.set()
        else:
            await Test_done.state4.set()
        m = await msg.answer(f'{test0.type} по теме "{test0.theme}" на {test0.count} заданий. Отправьте что-нибудь для начала(после этого выйти из работы будет нельзя, пока не выполните все задания)')
        await state.set_data({"id": int(msg.text), "u_id": msg.from_user.id, "m": m})
    except:
        await state.finish()
        await msg.answer("такой работы не существует")

@dp.message_handler(state=Test_done.state2)
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        m = await state.get_data()
        m = m["m"]
        await m.delete()
    except:
        pass
    id = await state.get_data()
    u_id = id["u_id"]
    id = id["id"]
    test = Test.select().where(Test.id == id)[-1]
    u_test = Testdone.select().where(Testdone.id == id, Testdone.u_id == u_id)[-1]
    try:
        a = await state.get_data()
        if a["answ"] == msg.text:
            u_test.result = u_test.result + 1
            u_test.save()
        u_test.answer = f'{u_test.answer}; {msg.text}'
        u_test.save()
    except:
        pass
    if len(u_test.slist) == 0:
        await msg.delete()
        await msg.answer("Поздравляю, тест завершен!", reply_markup=ReplyKeyboardRemove())
        await state.finish()
        return
    u_test.slist = u_test.slist.split("\n")

    t_kb = ReplyKeyboardMarkup()
    t_kb.add(KeyboardButton(f'{u_test.slist[1]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[2]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[3]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[4]}'))

    m1 = await msg.answer(f'{u_test.slist[0]}', reply_markup=t_kb)
    await state.set_data({"answ": u_test.slist[5], "m": m1, "id": id, "u_id": u_id})

    if len(u_test.slist) > 6:
        for i in range(7):
            u_test.slist.pop(0)
    else:
        for i in range(6):
            u_test.slist.pop(0)
    u_test.slist = "\n".join(u_test.slist)
    u_test.save()
    await msg.delete()

@dp.message_handler(state=[Test_done.state3, Test_done.state4])
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        m = await state.get_data()
        m = m["m"]
        await m.delete()
    except:
        pass
    id = await state.get_data()
    u_id = id["u_id"]
    id = id["id"]
    test = Test.select().where(Test.id == id)[-1]
    u_test = Testdone.select().where(Testdone.id == id, Testdone.u_id == u_id)[-1]
    u_test.answer = f'{u_test.answer}; {msg.text}'
    u_test.save()
    if len(u_test.slist) == 0:
        await msg.delete()
        await msg.answer("Поздравляю, работа завершена!", reply_markup=ReplyKeyboardRemove())
        await state.finish()
        return
    u_test.slist = u_test.slist.split("\n\n")

    m1 = await msg.answer(f'{u_test.slist[0]}')
    await state.set_data({"m": m1, "id": id, "u_id": u_id})

    u_test.slist.pop(0)
    u_test.slist = "\n\n".join(u_test.slist)
    u_test.save()
    await msg.delete()


