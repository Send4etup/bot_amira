from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb
from database import User, Test
import openai
from config import client

class Test_m(StatesGroup):
    state1 = State()
    state2 = State()
    state3 = State()



@dp.message_handler(IsTeacher(), commands=['create_task'])
async def create_task_command(msg: types.Message):
    await Test_m.state1.set()
    await msg.answer('Какой тип работы вы хотите выбрать?', reply_markup=type_kb)

@dp.message_handler(state=Test_m.state1)
async def theme_h(msg: types.Message, state: FSMContext):
    await Test_m.state2.set()
    try:
        test0 = Test.select()[-1]
        id = test0.id + 1
        some_test = Test.create(id=id, u_id=msg.from_user.id, theme="none", type=msg.text, count=0, test="none")
        some_test.save()
        await state.set_data({"id": id})
    except:
        id = 0
        some_test = Test.create(id=id, u_id=msg.from_user.id, theme="none", type=msg.text, count=0, test="none")
        some_test.save()
        await state.set_data({"id": id})
    await msg.answer("Какая будет тема у работы?", reply_markup=exit_kb)

@dp.message_handler(state=Test_m.state2)
async def theme_h(msg: types.Message, state: FSMContext):
    id = await state.get_data()
    id = id["id"]
    some_test = Test.select().where(Test.id == id)[-1]
    some_test.theme = msg.text
    some_test.save()
    await Test_m.state3.set()
    await msg.answer("Сколько будет заданий в работе?")

@dp.message_handler(state=Test_m.state3)
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        id = await state.get_data()
        id = id["id"]
        some_test = Test.select().where(Test.id == id)[-1]
        some_test.count = int(msg.text)
        some_test.save()
    except:
        await msg.answer("похоже, это не число")
        return
    await state.finish()
    m = await msg.answer("Отлично, запрос обрабатывается, это займет некоторое время.")
    test = Test.select().where(Test.id == id)[-1]

    if test.type == "тест":
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system",
                 "content": f'создай тест на {test.count} заданий в рамках школьной программы на следующую тему: "{test.theme}".'

                                    'Шаблон теста: '
                                    
                                    'вопрос.(с порядковым номером. Номер задания перед самим заданием [шаблон: {номер задания}. {текст задания}])'
                                    'вариант ответа 1(с новой строки, без порядкового номера или буквы)'
                                    'вариант ответа 2(с новой строки, без порядкового номера или буквы) '
                                    'вариант ответа 3(с новой строки, без порядкового номера или буквы) '
                                    'вариант ответа 4(с новой строки, без порядкового номера или буквы) '
                                    'правильный ответ их четырех вариантов(с новой строки и строго без ничего, кроме самого слова, которое является правильным ответом) '
                                    
                                    'Важно, чтобы кроме вопроса, вариантов ответа и правильного ответа ничего не было, чтобы не было номеров ответов. Должны быть только сам вопрос с его порядковым номером, варианты ответа и правильный ответ без их порядковых номеров и букв. Каждый новый вопрос должен записываться через строчку'},
                # {"role": "user", "content": args}
            ],
        )
        response_text = response.choices[0].message.content
        test.test = response_text
        test.save()
        await msg.answer("Ваш тест готов, его id в следующем сообщении")
        await msg.answer(f'{test.id}')
        textlist = response_text.split("\n\n")
        text = ""
        b = 1
        for i in textlist:
            i = i.split("\n")
            text = f'{text}\n{i[0]}\n1) {i[1]}\n2) {i[2]}\n3) {i[3]}\n4) {i[4]}\nПравильный ответ: {i[5]}\n\n'
            b += 1
        await msg.answer(f'сама работа для ознакомления:\n\n{text}')
    elif test.type == "самостоятельная":
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system",
                 "content": f'создай самостоятельную работу на {test.count} заданий в рамках школьной программы на следующую тему: "{test.theme}".'

                            f'Важно, чтобы каждое новое задание из {test.count} заданий было написано через строчку, строго в остальных местах строчки пропускаться не должны. Кроме самих заданий ничего не должно быть. Не должно быть ни названия, ни комментариев'},
                # {"role": "user", "content": args}
            ],
        )
        response_text = response.choices[0].message.content
        test.test = response_text
        test.save()
        await msg.answer("Ваша самостоятельная работа готова, её id в следующем сообщении")
        await msg.answer(f'{test.id}')
        await msg.answer(f'сама работа для ознакомления:\n\n{response_text}')
    else:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system",
                 "content": f'создай контрольную работу на {test.count} заданий в рамках школьной программы на следующую тему: "{test.theme}".'

                            f'Важно, чтобы каждое новое задание из {test.count} заданий было написано через строчку, строго в остальных местах строчки пропускаться не должны. Кроме самих заданий ничего не должно быть. Не должно быть ни названия, ни комментариев'},
                # {"role": "user", "content": args}
            ],
        )
        response_text = response.choices[0].message.content
        test.test = response_text
        test.save()
        await msg.answer("Ваша контрольная работа готова, её id в следующем сообщении")
        await msg.answer(f'{test.id}')
        await msg.answer(f'сама работа для ознакомления:\n\n{response_text}')
    await m.delete()


