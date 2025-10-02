import base64

from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb, stop_kb
from database import User, Test, Talking
import openai
from config import client

class Talk(StatesGroup):
    state1 = State()

@dp.message_handler(text="Завершить", state=Talk.state1)
async def stop_h(msg: types.Message, state: FSMContext):
    await state.finish()
    dialog = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
    dialog.delete_instance()
    await msg.answer("Вы завершили диалог с нейросетью", reply_markup=ReplyKeyboardRemove())

@dp.message_handler(commands="talk")
async def talk_h(msg: types.Message):
    try:
        dialog = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
        dialog.delete_instance()
    except:
        pass
    await msg.answer("вы вошли в режим диалога с нейросетью. В любой момент можно завершить диалог, нажав на соответствующую кнопку в меню кнопок", reply_markup=stop_kb)
    dialog = Talking.create(u_id=msg.from_user.id, data='[]')
    dialog.save()
    await Talk.state1.set()

@dp.message_handler(content_types=types.ContentTypes.PHOTO, state=Talk.state1)
async def photo_h(msg: types.Message):
    cap = msg.caption
    photo = msg.photo[-1]
    file_id = photo.file_id
    file = await bot.get_file(file_id)
    downloaded_file = await bot.download_file(file.file_path)
    encoded_image = base64.b64encode(downloaded_file.getvalue()).decode('utf-8')
    dialog = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
    data = eval(dialog.data)
    data.append({"role": "user", "content": [{
                "type": "image_url",
                "image_url":
        {
        "url": f"data:image/jpeg;base64,{encoded_image}"
        }
        }]})
    data.append({"role": "user",
             "content": f'{cap}', })
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=data
    )
    text = response.choices[0].message.content
    data.append({"role": "assistant", "content": text})
    dialog.data = f'{data}'
    dialog.save()
    await msg.answer(f'{text}')


@dp.message_handler(state=Talk.state1)
async def stop_h(msg: types.Message, state: FSMContext):
    dialog = Talking.select().where(Talking.u_id == msg.from_user.id)[-1]
    data = eval(dialog.data)
    data.append({"role": "user", "content": msg.text})
    await bot.send_chat_action(chat_id=msg.from_user.id, action="typing")
    response = client.chat.completions.create(
        model="gpt-4o",

        messages=data,
    )
    response_text = response.choices[0].message.content
    data.append({"role": "assistant", "content": response_text})
    dialog.data = f'{data}'
    dialog.save()
    await msg.answer(f'{response_text}')
