from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb
from database import User, Test, Testtrain
import openai
from config import client
import asyncio


class Test_t(StatesGroup):
    state1 = State()
    state2 = State()
    state3 = State()
    state4 = State()
    state5 = State()
    state6 = State()



@dp.message_handler(text="Отмена", state=[Test_t.state1, Test_t.state2, Test_t.state3, Test_t.state4, Test_t.state5, Test_t.state6])
async def exit_handler(msg: types.Message, state: FSMContext):
    u_id = msg.from_user.id
    try:
        s = Testtrain.select().where(Testtrain.u_id == u_id)[-1]
        s.delete_instance()
    except:
        pass
    await state.finish()
    await msg.answer('вы отменили действие', reply_markup=ReplyKeyboardRemove())






@dp.message_handler(commands=['training'])
async def create_task_command(msg: types.Message):
    if Testtrain.select().where(Testtrain.u_id == msg.from_user.id):
        a = Testtrain.select().where(Testtrain.u_id == msg.from_user.id)[-1]
        a.delete_instance()
    await Test_t.state1.set()
    await msg.answer('Какой тип работы вы хотите выбрать?', reply_markup=type_kb)


@dp.message_handler(state=Test_t.state1)
async def theme_h(msg: types.Message, state: FSMContext):
    await Test_t.state2.set()
    r = 0
    if msg.text != "тест":
        r = -1
    some_test = Testtrain.create(u_id=msg.from_user.id, theme="none", type=msg.text, count=0, test="", answer="Ответы ученика", slist="", result=r, max=0)
    some_test.save()
    await msg.answer("Какая будет тема у работы?", reply_markup=exit_kb)


@dp.message_handler(state=Test_t.state2)
async def theme_h(msg: types.Message, state: FSMContext):
    some_test = Testtrain.select().where(Testtrain.u_id == msg.from_user.id)[-1]
    some_test.theme = msg.text
    some_test.save()
    await Test_t.state3.set()
    await msg.answer("Сколько будет заданий в работе?")


@dp.message_handler(state=Test_t.state3)
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        some_test = Testtrain.select().where(Testtrain.u_id == msg.from_user.id)[-1]
        some_test.count = int(msg.text)
        some_test.save()
    except:
        await msg.answer("похоже, это не число")
        return
    m = await msg.answer("Отлично, запрос обрабатывается, это займет некоторое время.")
    test = Testtrain.select().where(Testtrain.u_id == msg.from_user.id)[-1]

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
                            'правильный ответ из четырех вариантов(с новой строки и строго без ничего, кроме самого слова, которое является правильным ответом) '

                            'Важно, чтобы кроме вопроса, вариантов ответа и правильного ответа ничего не было, чтобы не было номеров ответов. Должны быть только сам вопрос с его порядковым номером, варианты ответа и правильный ответ без их порядковых номеров и букв. Только каждый новый вопрос должен записываться через строчку, а во всех остальных случая строку строго нельзя пропускать'},
                # {"role": "user", "content": args}
            ],
        )
        response_text = response.choices[0].message.content
        test.test = response_text
        test.slist = response_text
        test.save()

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
        test.slist = response_text
        test.save()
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
        test.slist = response_text
        test.save()
    await m.delete()
    m = await msg.answer(
        f'{test.type} по теме "{test.theme}" на {test.count} заданий. Отправьте что-нибудь для начала(после этого выйти из работы будет нельзя, пока не выполните все задания)')
    if test.type == "тест":
        await Test_t.state4.set()
    elif test.type == "самостоятельная":
        await Test_t.state5.set()
    else:
        await Test_t.state6.set()
    await state.set_data({"m": m})






@dp.message_handler(state=Test_t.state4)
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        m = await state.get_data()
        m = m["m"]
        await m.delete()
    except:
        pass
    u_id = msg.from_user.id
    u_test = Testtrain.select().where(Testtrain.u_id == u_id)[-1]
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
        tests_kb = InlineKeyboardMarkup()
        tests_kb.add(InlineKeyboardButton(text="результат", callback_data=f'checking'))
        await msg.answer("Поздравляю, тест завершен!", reply_markup=tests_kb)
        await state.finish()
        return
    u_test.slist = u_test.slist.split("\n")

    t_kb = ReplyKeyboardMarkup()
    t_kb.add(KeyboardButton(f'{u_test.slist[1]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[2]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[3]}'))
    t_kb.add(KeyboardButton(f'{u_test.slist[4]}'))

    m1 = await msg.answer(f'{u_test.slist[0]}', reply_markup=t_kb)
    await state.set_data({"answ": u_test.slist[5], "m": m1})

    if len(u_test.slist) > 6:
        for i in range(7):
            u_test.slist.pop(0)
    else:
        for i in range(6):
            u_test.slist.pop(0)
    u_test.slist = "\n".join(u_test.slist)
    u_test.save()
    await msg.delete()

@dp.message_handler(state=[Test_t.state5, Test_t.state6])
async def theme_h(msg: types.Message, state: FSMContext):
    try:
        m = await state.get_data()
        m = m["m"]
        await m.delete()
    except:
        pass
    u_id = msg.from_user.id
    u_test = Testtrain.select().where(Testtrain.u_id == u_id)[-1]
    u_test.answer = f'{u_test.answer}; {msg.text}'
    u_test.save()
    if len(u_test.slist) == 0:
        await msg.delete()
        tests_kb = InlineKeyboardMarkup()
        tests_kb.add(InlineKeyboardButton(text="результат", callback_data=f'checking'))
        await msg.answer("Поздравляю, тест завершен!", reply_markup=tests_kb)
        await state.finish()
        return
    u_test.slist = u_test.slist.split("\n\n")

    m1 = await msg.answer(f'{u_test.slist[0]}')
    await state.set_data({"m": m1, "u_id": u_id})

    u_test.slist.pop(0)
    u_test.slist = "\n\n".join(u_test.slist)
    u_test.save()
    await msg.delete()
    
    
    
@dp.callback_query_handler(text="checking")
async def choose_call(call: types.CallbackQuery):
    await call.answer("кнопка нажата")
    try:
        work = Testtrain.select().where(Testtrain.u_id == call.message.chat.id)[-1]
    except:
        await call.message.answer("вы уже нажимали кнопку")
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
    await call.message.answer(f'тип работы: {work.type}\n\n{text}')


    info = ""
    if work.type == "тест":
        user = await bot.get_chat(work.u_id)
        answ = work.answer[16:]
        info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {work.result}/{work.count}\n\n'
        await call.message.answer(f'{info}')
        await asyncio.sleep(0.5)


    else:
        user = await bot.get_chat(work.u_id)
        answ = work.answer[19:]
        if work.result == -1:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system",
                     "content": f'Оцени, сколько баллов можно максимально получить за полностью правильно выполненную следующую работу,'
                                f'исходя из сложности заданий:'
                                f'"{work.test}"'
                                f'Затем оцени работу пользователя, который отправит ответы на каждое задание, разделенные символом ";"'
                                f'и отправь только количество баллов пользователя и максимальное количесто баллов по следующему шаблону: '
                                f'[баллы пользователя]/[максимально возможное количество баллов] '
                                f'(оба числа должны быть натуральными, все должно быть строго по шаблону, комментарии не уместны)'},
                    {"role": "user", "content": answ}
                ],
            )
            response_text = response.choices[0].message.content
            info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {response_text}'
            res = response_text.split('/')
            work.result = int(res[0])
            work.max = int(res[1])
            work.save()
        else:
            info = f'Пользователь: @{user.username}\nОтветы пользователя: {answ}\nРезультат: {work.result}/{work.max}'
        await call.message.answer(f'{info}')
        await asyncio.sleep(0.5)
    work.delete_instance()
