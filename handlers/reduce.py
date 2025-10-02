import os

from aiogram import types

from filters.teacher_f import IsTeacher
from loader import dp, bot
from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from keyboards import Choose_kb, exit_kb, type_kb, red_kb, redtype_kb, ret_kb
from database import User, Test, Testtrain, Reduce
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









class Red(StatesGroup):
    state1 = State()
    state3 = State()
    state4 = State()
    state2 = State()

@dp.message_handler(text="Отмена", state=[Red.state1, Red.state2, Red.state3, Red.state4])
async def red_handler(msg: types.Message, state: FSMContext):
    await state.finish()
    try:
        user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
        user.delete_instance()
        os.remove(os.path.join("documents", f'{msg.from_user.id}_all.txt'))
    except:
        pass
    await msg.answer("Вы отменили действие", reply_markup=ReplyKeyboardRemove())

@dp.message_handler(commands="reduce")
async def red_handler(msg: types.Message):
    await Red.state1.set()
    try:
        user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[0]
        user.delete_instance()
    except:
        pass
    user = Reduce.create(u_id=msg.from_user.id, data="", type="", lvl="50", rettype="")
    user.save()
    await msg.answer("Выберите тип сжатия", reply_markup=redtype_kb)


@dp.message_handler(state=Red.state1)
async def type_handler(msg: types.Message, state: FSMContext):
    await Red.state3.set()
    user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[0]
    user.type = msg.text
    user.save()
    await msg.answer("Выберите, какой процент информации должен сохраниться", reply_markup=exit_kb)

@dp.message_handler(state=Red.state3)
async def type_handler(msg: types.Message, state: FSMContext):
    await Red.state4.set()
    user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[0]
    user.lvl = msg.text
    user.save()
    await msg.answer("Выберите формат сжатого текста(текст, word, txt), который вы получите", reply_markup=ret_kb)

@dp.message_handler(state=Red.state4)
async def type_handler(msg: types.Message, state: FSMContext):
    await Red.state2.set()
    user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[0]
    user.rettype = msg.text
    user.save()
    await msg.answer("Отправьте текст, который хотите сжать, фото с текстом, или файл. Когда все будет отправлено нажмите соответствующую кнопку в меню кнопок.", reply_markup=red_kb)


@dp.message_handler(content_types=types.ContentTypes.PHOTO, state=Red.state2)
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
    user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
    user.data = f'{user.data}\n{text}'
    await m.delete()
    await msg.answer("Изображение обработано(Нажмите 'сжать', если на этом все)")
    user.save()

@dp.message_handler(state=Red.state2, content_types=types.ContentTypes.DOCUMENT)
async def doc_h(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, файл загружается")
    doc = await msg.document.get_file()
    suf = Path(doc["file_path"]).suffix
    path = os.path.join("documents", f'{msg.from_user.id}.{suf}')
    await msg.document.download(destination_file=path)
    if suf == ".txt":
        with open(path, "r", encoding='utf-8') as text_file:
            text = text_file.read()
            user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
            user.data = f'{user.data}\n{text}'
            user.save()
    elif suf == ".docx":
        doc = Document(path)
        full_text = []
        for paragraph in doc.paragraphs:
            full_text.append(paragraph.text)
        text = '\n'.join(full_text)
        user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
        user.data = f'{user.data}\n{text}'
        user.save()
    else:
        parsed = parser.from_file(path)
        text = parsed["content"]
        user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
        user.data = f'{user.data}\n{text}'
        user.save()
    await m.delete()
    await msg.answer("Файл загружен(Нажмите 'сжать', если на этом все)")
    os.remove(path)






@dp.message_handler(text="Сжать", state=Red.state2)
async def red_handler(msg: types.Message, state: FSMContext):
    try:
        user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
        with open(os.path.join("documents", f'{msg.from_user.id}_all.txt'), "w", encoding="utf-8") as file:
            file.write(user.data)
        m = await msg.answer("Отлично. Идет процесс сжатия")

        doc_loader = TextLoader(os.path.join("documents", f'{msg.from_user.id}_all.txt'), encoding="utf-8")
        document = doc_loader.load()
        text_splitter = CharacterTextSplitter(chunk_size=512, chunk_overlap=0)
        split_docs = text_splitter.split_documents(document)
        # openai_embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        openai_embeddings = HuggingFaceEmbeddings()
        db = Chroma.from_documents(documents=split_docs, embedding=openai_embeddings)


        tex = user.data
        if user.type == "Узнать основную информацию":

            question = f"Ты ученик. Тебе дали большой обьем информации. Твоя задача сделать вижимку и обьяснить мне содержимое текста, которым ты располагаешь. Сохрани до {user.lvl}% информации из текста выделяя главное и отбрасывания второстепенное."
            chain = load_qa_chain(ChatOpenAI(model_name="gpt-4", openai_api_key=OPENAI_API_KEY), chain_type="stuff")
            def get_answer(query):
                answer = chain.run(input_documents=db.similarity_search(query), question=query)
                return answer
            response_text = get_answer(question)
            os.remove(os.path.join("documents", f'{msg.from_user.id}_all.txt'))
        else:
            question = f"Ты ученик. Тебе дали большой обьем информации. Твоя задача сделать конспект, вижимку информации из текста, которым ты располагаешь, выделяя главное и отбрасывания второстепенное. Сохрани до {user.lvl}% информации."
            chain = load_qa_chain(ChatOpenAI(model_name="gpt-4", openai_api_key=OPENAI_API_KEY), chain_type="stuff")

            def get_answer(query):
                answer = chain.run(input_documents=db.similarity_search(query), question=query)
                return answer

            response_text = get_answer(question)
            os.remove(os.path.join("documents", f'{msg.from_user.id}_all.txt'))
        await m.delete()
        if user.rettype == "текст":
            await msg.answer(f'{response_text}', reply_markup=ReplyKeyboardRemove())
            user.delete_instance()
        elif user.rettype == "word":
            doc = Document()
            doc.add_paragraph(response_text)
            path = os.path.join("documents", f'{msg.from_user.id}.docx')
            doc.save(path)
            await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path), reply_markup=ReplyKeyboardRemove())
            os.remove(path)
            user.delete_instance()
        else:
            path = os.path.join("documents", f'{msg.from_user.id}.txt')
            with open(path, 'w', encoding='utf-8') as file:
                file.write(response_text)
            await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path), reply_markup=ReplyKeyboardRemove())
            os.remove(path)
            user.delete_instance()

    except:
        await msg.answer("Вы не предоставили текст для сжатия")
        return
    await state.finish()


@dp.message_handler(state=Red.state2)
async def red_handler(msg: types.Message, state: FSMContext):
    # urls = re.findall(r'https?://[^\s]+', msg.text)
    # if len(urls) > 0:
    #
    #     user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
    #     m = await msg.answer("Отлично. Идет процесс сжатия")
    #     tex = user.data
    #
    #     if user.type == "Узнать основную информацию":
    #         mes = [
    #             {"role": "system",
    #              "content": f"Ты ученик. Тебе дали большой обьем информации. Твоя задача сделать вижимку и обьяснить мне содержимое ссылки: {urls[0]}. Сохрани до {user.lvl}% информации из текста выделяя главное и отбрасывания второстепенное.", },
    #         ]
    #         response = client.chat.completions.create(
    #             model="gpt-4",
    #             messages=mes,
    #         )
    #         response_text = response.choices[0].message.content
    #
    #
    #
    #     else:
    #         mes = [
    #             {"role": "system",
    #              "content": f"Ты ученик. Тебе дали большой обьем информации. Твоя задача сделать конспект, вижимку информации из ссылки: {urls[0]}, выделяя главное и отбрасывания второстепенное. Сохрани до {user.lvl}% информации.", },
    #         ]
    #         response = client.chat.completions.create(
    #             model="gpt-4",
    #             messages=mes,
    #         )
    #         response_text = response.choices[0].message.content
    #
    #     if user.rettype == "текст":
    #         await msg.answer(f'{response_text}', reply_markup=ReplyKeyboardRemove())
    #         user.delete_instance()
    #     elif user.rettype == "word":
    #         doc = Document()
    #         doc.add_paragraph(response_text)
    #         path = os.path.join("documents", f'{msg.from_user.id}.docx')
    #         doc.save(path)
    #         await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path), reply_markup=ReplyKeyboardRemove())
    #         os.remove(path)
    #         user.delete_instance()
    #     else:
    #         path = os.path.join("documents", f'{msg.from_user.id}.txt')
    #         with open(path, 'w', encoding='utf-8') as file:
    #             file.write(response_text)
    #         await bot.send_document(chat_id=msg.from_user.id, document=types.InputFile(path), reply_markup=ReplyKeyboardRemove())
    #         os.remove(path)
    #         user.delete_instance()
    #     await state.finish()
    user = Reduce.select().where(Reduce.u_id == msg.from_user.id)[-1]
    user.data = f'{user.data}\n{msg.text}'
    user.save()
    await msg.answer("текст загружен(нажмите 'сжать', если на этом все)")