import os

from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb, red_kb, redtype_kb, ret_kb, r_kb2, ready_kb
from database import User, Test, Testtrain, Reduce, Quot
import openai
from config import client, OPENAI_API_KEY
import asyncio
import base64
from pathlib import Path
import re
from docx import Document
from tika import parser




from dotenv import load_dotenv


from langchain.chains.question_answering import load_qa_chain
from langchain.embeddings import OpenAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma


from langchain.document_loaders import TextLoader, DirectoryLoader

from langchain.text_splitter import CharacterTextSplitter




from langchain.chains import RetrievalQAWithSourcesChain

from langchain_openai import ChatOpenAI

import os









class Qu(StatesGroup):
    state1 = State()
    state3 = State()
    state4 = State()
    state2 = State()


@dp.message_handler(state=[Qu.state1, Qu.state2, Qu.state3, Qu.state4], text="Отмена")
async def ex_command(msg: types.Message, state: FSMContext):
    try:
        user = Quot.select().where(Quot.id == msg.from_user.id)[0]
        user.delete_instance()
        await state.finish()
    except:
        await state.finish()
    await msg.answer("вы вышли", reply_markup=ReplyKeyboardRemove())



@dp.message_handler(commands=['quotation'])
async def qu_command(msg: types.Message):
    try:
        user = Quot.select().where(Quot.id == msg.from_user.id)[0]
        user.data = ""
        user.plan = ""
        await msg.answer("Отправьте материал, по которому будет создана цитатная характеристика", reply_markup=r_kb2)
        await Qu.state1.set()
    except:
        user = Quot.create(u_id=msg.from_user.id, data="", plan="", rettype="текст")
        await msg.answer("Отправьте материал, по которому будет создана цитатная характеристика", reply_markup=r_kb2)
        await Qu.state1.set()


# данные



@dp.message_handler(content_types=types.ContentTypes.PHOTO, state=Qu.state1)
async def photo_h(msg: types.Message, state: FSMContext):
    photo = msg.photo[-1]
    m = await msg.answer("изображение обрабатывается, подождите")
    file_id = photo.file_id
    file = await bot.get_file(file_id)
    downloaded_file = await bot.download_file(file.file_path)
    encoded_image = base64.b64encode(downloaded_file.getvalue()).decode('utf-8')
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system",
             "content": "Выпиши текст, изображенный на фото, которое отправить пользователь в виде base64. В ответе должен содержаться только текст фото, комментариев быть не должно.", },
            {"role": "user", "content": [{
                "type": "image_url",
                "image_url":
        {
        "url": f"data:image/jpeg;base64,{encoded_image}"
        }
        }]}
        ],
    )
    text = response.choices[0].message.content
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
    user.data = f'{user.data}\n{text}'
    await m.delete()
    await msg.answer("Изображение обработано(Нажмите 'готово', если на этом все)")
    user.save()

@dp.message_handler(state=Qu.state1, content_types=types.ContentTypes.DOCUMENT)
async def doc_h(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, файл загружается")
    doc = await msg.document.get_file()
    suf = Path(doc["file_path"]).suffix
    path = os.path.join("documents", f'{msg.from_user.id}.{suf}')
    await msg.document.download(destination_file=path)
    if suf == ".txt":
        with open(path, "r", encoding='utf-8') as text_file:
            text = text_file.read()
            user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
            user.data = f'{user.data}\n{text}'
            user.save()
    elif suf == ".docx":
        doc = Document(path)
        full_text = []
        for paragraph in doc.paragraphs:
            full_text.append(paragraph.text)
        text = '\n'.join(full_text)
        user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
        user.data = f'{user.data}\n{text}'
        user.save()
    else:
        parsed = parser.from_file(path)
        text = parsed["content"]
        user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
        user.data = f'{user.data}\n{text}'
        user.save()
    await m.delete()
    await msg.answer("Файл загружен(Нажмите 'готово', если на этом все)")
    os.remove(path)



@dp.message_handler(state=Qu.state1, text="Готово")
async def qur_handler(msg: types.Message, state: FSMContext):
    await Qu.state3.set()
    await msg.answer("выберите формат получения", reply_markup=ret_kb)

@dp.message_handler(state=Qu.state3)
async def qur_handler(msg: types.Message, state: FSMContext):
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
    user.rettype = msg.text
    user.save()
    await Qu.state2.set()
    await msg.answer("Теперь отправьте план в удобном для вас формате(если он есть)", reply_markup=r_kb2)


@dp.message_handler(state=Qu.state1)
async def qut_handler(msg: types.Message, state: FSMContext):
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
    user.data = f'{user.data}\n{msg.text}'
    user.save()
    await msg.answer("текст загружен(нажмите 'готово', если на этом все)")




@dp.message_handler(content_types=types.ContentTypes.PHOTO, state=Qu.state2)
async def photo_h(msg: types.Message, state: FSMContext):
    photo = msg.photo[-1]
    m = await msg.answer("изображение обрабатывается, подождите")
    file_id = photo.file_id
    file = await bot.get_file(file_id)
    downloaded_file = await bot.download_file(file.file_path)
    encoded_image = base64.b64encode(downloaded_file.getvalue()).decode('utf-8')
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system",
             "content": "Выпиши текст, изображенный на фото, которое отправить пользователь в виде base64. В ответе должен содержаться только текст фото, комментариев быть не должно.", },
            {"role": "user", "content": [{
                "type": "image_url",
                "image_url":
                    {
                        "url": f"data:image/jpeg;base64,{encoded_image}"
                    }
            }]}
        ],
    )
    text = response.choices[0].message.content
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
    user.plan = f'{user.data}\n{text}'
    await m.delete()
    await msg.answer("Изображение обработано(Нажмите 'готово', если на этом все)")
    user.save()


@dp.message_handler(state=Qu.state2, content_types=types.ContentTypes.DOCUMENT)
async def doc_h(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, файл загружается")
    doc = await msg.document.get_file()
    suf = Path(doc["file_path"]).suffix
    path = os.path.join("documents", f'{msg.from_user.id}.{suf}')
    await msg.document.download(destination_file=path)
    if suf == ".txt":
        with open(path, "r", encoding='utf-8') as text_file:
            text = text_file.read()
            user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
            user.plan = f'{user.data}\n{text}'
            user.save()
    elif suf == ".docx":
        doc = Document(path)
        full_text = []
        for paragraph in doc.paragraphs:
            full_text.append(paragraph.text)
        text = '\n'.join(full_text)
        user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
        user.plan = f'{user.data}\n{text}'
        user.save()
    else:
        parsed = parser.from_file(path)
        text = parsed["content"]
        user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
        user.plan = f'{user.data}\n{text}'
        user.save()
    await m.delete()
    await msg.answer("Файл загружен(Нажмите 'готово', если на этом все)")
    os.remove(path)





@dp.message_handler(state=Qu.state2, text=["Нет", "Готово"])
async def type_handler(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, запрос обрабатывается")
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[0]
    prompt = user.plan
    if len(user.data) == 0:
        await msg.answer("Ошибка: вы не предоставили материал")
    else:
        def get_answer(query):
            answer = chain.run(input_documents=db.similarity_search(query), question=query)
            return answer
        user.data = f'{user.data}\n\nПлан работы, используй его обязательно при создании цитатной характеристики, если снизу не пусто:\n{user.plan}'

        with open(os.path.join("documents", f'{msg.from_user.id}_all.txt'), "w", encoding="utf-8") as file:
            file.write(user.data)
        doc_loader = TextLoader(os.path.join("documents", f'{msg.from_user.id}_all.txt'), encoding="utf-8")
        document = doc_loader.load()
        text_splitter = CharacterTextSplitter(chunk_size=512, chunk_overlap=0)
        split_docs = text_splitter.split_documents(document)
        # openai_embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        openai_embeddings = HuggingFaceEmbeddings()
        db = Chroma.from_documents(documents=split_docs, embedding=openai_embeddings)
        chain = load_qa_chain(ChatOpenAI(model_name="gpt-4o", openai_api_key=OPENAI_API_KEY),
                                chain_type="stuff")
        text = ("Ты прилежный ученик, школьник. Ты должен создать цитатную характеристику персонажей предоставленного тебе произведения. Выполни задание по плану, находящемуся в конце предоставленного тебе материала, если сам план есть. Цитатная характеристика персонажей — это описание внешности, происхождения, образования и черт характера того или иного"
                " персонажа при помощи цитат из произведения.)"

                        "Цитатная характеристика даёт возможность наиболее точно описать героя."

                            "Чтобы составить хорошую характеристику, нужно выбрать из произведения только те отрывки, которые наиболее точно описывают персонажа. Например:[внешность персонажа: цитата, описывающая внешность соответствующего героя]")
        response_text = get_answer(text)
        os.remove(os.path.join("documents", f'{msg.from_user.id}_all.txt'))

    if user.rettype == "текст":
        await msg.answer(f'{response_text}', reply_markup=ReplyKeyboardRemove())
        user.delete_instance()
    elif user.rettype == "word":
        doc = Document()
        doc.add_paragraph(response_text)
        path = os.path.join("documents", f'{msg.from_user.id}.docx')
        doc.save(path)
        await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path),
                                reply_markup=ReplyKeyboardRemove())
        os.remove(path)
        user.delete_instance()
    else:
        path = os.path.join("documents", f'{msg.from_user.id}.txt')
        with open(path, 'w', encoding='utf-8') as file:
            file.write(response_text)
        await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path),
                                reply_markup=ReplyKeyboardRemove())
        os.remove(path)
        user.delete_instance()
        await m.delete()
    await state.finish()


@dp.message_handler(state=Qu.state2)
async def qut_handler(msg: types.Message, state: FSMContext):
    user = Quot.select().where(Quot.u_id == msg.from_user.id)[-1]
    user.plan = f'{user.data}\n{msg.text}'
    user.save()
    await msg.answer("текст загружен(нажмите 'готово', если на этом все)")

