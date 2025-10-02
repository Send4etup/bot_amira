from aiogram import types
from aiogram.utils.callback_data import CallbackData

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb
from database import User, Test, Testdone
import openai
from config import client
import asyncio

nd = CallbackData("post", "id")

class Chek_t(StatesGroup):
    state1 = State()
    state2 = State()
    state3 = State()
    state4 = State()


@dp.message_handler(IsTeacher(), commands=['check_task'])
async def command_check(msg: types.Message):
    works = Test.select().where(Test.u_id == msg.from_user.id)
    tests_kb = InlineKeyboardMarkup()
    for i in works:
        tests_kb.add(InlineKeyboardButton(text=i.theme, callback_data=f'{i.id}'))
    await msg.answer("Выберите тест, который хотите проверить", reply_markup=tests_kb)



@dp.callback_query_handler(nd.filter())
async def del_call(call: types.CallbackQuery, callback_data: dict):
    id = callback_data["id"]
    work = Test.select().where(Test.id == id)[-1]
    work.delete_instance()
    works = Testdone.select().where(Testdone.id == id)
    for i in works:
        i.delete_instance()
    await call.answer(text="Тест удален", show_alert=True)




@dp.callback_query_handler()
async def choose_call(call: types.CallbackQuery):
    a = call.data
    a = int(a)
    try:
        work = Test.select().where(Test.id == a)[-1]
        await call.answer(text="Вы нажали кнопку")
    except:
        await call.answer(text="Тест удален", show_alert=True)
        return
    if work.type == "тест":
        textlist = work.test.split("\n\n")
        text = ""
        b = 1
        for i in textlist:
            i = i.split("\n")
            text = f'{text}\n{i[0]}\n1) {i[1]}\n2) {i[2]}\n3) {i[3]}\n4) {i[4]}\nПравильный ответ: {i[5]}\n\n'
            b += 1
    else:
        text = work.test
    del_kb = InlineKeyboardMarkup().add(InlineKeyboardButton(text="Удалить тест", callback_data=nd.new(id=a)))
    await call.message.answer(f'тип работы: {work.type}\n\n{text}', reply_markup=del_kb)
    works = Testdone.select().where(Testdone.id == a)


    info = ""
    if work.type == "тест":
        for i in works:
            user = await bot.get_chat(i.u_id)
            answ = i.answer[16:]
            info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {i.result}/{work.count}\n\n'
            await call.message.answer(f'{info}')
            await asyncio.sleep(0.5)


    else:
        for i in works:
            user = await bot.get_chat(i.u_id)
            answ = i.answer[19:]
            if i.result == -1:
                response = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system",
                         "content": f'Оцени, сколько баллов можно максимально получить за полностью правильно выполненную следующую работу, исходя из сложности заданий:'
                                    f'"{work.test}"'
                                    f'Затем оцени работу пользователя, который отправит ответы на каждое задание, разделенные символом ";" и отправь только количество баллов пользователя и максимальное количесто баллов по следующему шаблону: [баллы пользователя]/[максимально возможное количество баллов] (оба числа должны быть натуральными, все должно быть строго по шаблону, комментарии не уместны)'},
                        {"role": "user", "content": answ}
                    ],
                )
                response_text = response.choices[0].message.content
                info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {response_text}'
                res = response_text.split('/')
                i.result = int(res[0])
                i.max = int(res[1])
                i.save()
            else:
                info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {i.result}/{i.max}'
            await call.message.answer(f'{info}')
            await asyncio.sleep(0.5)

