import os

from keyboards import exit_kb
from loader import dp
from aiogram import types
from database import User, Talking
from filters.subs import HaveSubs
import openai
from config import client
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from aiogram.types import ReplyKeyboardRemove

class Edu(StatesGroup):
    state1 = State()
    state2 = State()
    state3 = State()
    state4 = State()



@dp.message_handler(text="Отмена", state=[Edu.state1, Edu.state2, Edu.state3, Edu.state4])
async def Edu_handler(msg: types.Message, state: FSMContext):
    await state.finish()
    try:
        user = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
        user.delete_instance()
    except:
        pass
    await msg.answer("Вы отменили действие", reply_markup=ReplyKeyboardRemove())

@dp.message_handler(commands=['edu_topic'])
async def command_help(msg: types.Message):
    await msg.answer("Отправьте тему", reply_markup=exit_kb)
    await Edu.state1.set()
    Talking.create(u_id=msg.from_user.id, data='')

@dp.message_handler(state=Edu.state1)
async def command_help(msg: types.Message, state: FSMContext):
    args = msg.text
    m = await msg.answer('Подождите, запрос обрабатывается...')
    mes = [
            {"role": "system",
             "content": "Объясни на русском языке максимально информативно школьную тему, которую отправит пользователь, так, чтобы понял любой. Используй только те символы, которые поддерживает мессенджер телеграм, не используй какое либо выделение текста."
                        "После объяснения задай ключевые вопросы, чтобы выяснить, насколько хорошо пользователь понял задачу"},
            {"role": "user", "content": args},
        ]
    response = client.chat.completions.create(
        model="gpt-4o",
        messages= mes,
        # extra_body={"response_format": {"type": "json_object"}}
    )
    response_text = response.choices[0].message.content
    mes.append({"role": "assistant", "content": response_text})
    talk = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
    talk.data = f'{mes}'
    talk.save()
    await m.delete()
    await Edu.state2.set()
    await msg.answer(f'{response_text}', reply_markup=exit_kb)


@dp.message_handler(state=Edu.state2)
async def command_help(msg: types.Message, state: FSMContext):
    args = msg.text
    m = await msg.answer('Подождите, запрос обрабатывается...')
    talk = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
    mes = talk.data
    mes = eval(mes)
    mes.append({"role": "system", "content": "если объяснения пользователя будут на более чем 65% верными,то напиши коротко 'да', без комментариев(нужно для четеого алгоритма),"
                                             "Иначе распиши проблему, почему его ответ неверный, скажи о том, что нужно попытаться еще раз."})
    mes.append({"role": "user", "content": args})
    response = client.chat.completions.create(
        model="gpt-4o",
        messages= mes,
        # extra_body={"response_format": {"type": "json_object"}}
    )
    response_text = response.choices[0].message.content
    if(response_text == "да"):
        await msg.answer("Вы хорошо поняли тему, молодец.")
        talk.delete_instance()
        await state.finish()
    mes.append({"role": "assistant", "content": response_text})
    talk.data = f'{mes}'
    talk.save()
    await Edu.state2.set()
    await msg.answer(f'{response_text}')