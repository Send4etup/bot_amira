import base64

from filters.teacher_f import IsTeacher
from keyboards import exit_kb, estype_kb, kind_kb_1, kind_kb_2, style_kb, no_kb, ready_kb, ret_kb
from loader import dp, bot
from aiogram import types
from database import User, Essay
from filters.subs import HaveSubs
import openai
from config import client, OPENAI_API_KEY
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import StatesGroup, State
from aiogram.types import ReplyKeyboardRemove
from tika import parser
import os
from pathlib import Path
from pdf2image import convert_from_path
from io import BytesIO
import base64
from docx import Document




from langchain.chains.question_answering import load_qa_chain
from langchain.embeddings import OpenAIEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma


from langchain.document_loaders import TextLoader, DirectoryLoader

from langchain.text_splitter import CharacterTextSplitter




from langchain.chains import RetrievalQAWithSourcesChain

from langchain_openai import ChatOpenAI






class Write(StatesGroup):
    state1 = State()
    state0 = State()
    state2 = State()
    state3 = State()
    state5 = State()
    state4 = State()
    state6 = State()

# some values


@dp.message_handler(text="Отмена", state=[Write.state1, Write.state2, Write.state3, Write.state4, Write.state5, Write.state6, Write.state0])
async def write_handler(msg: types.Message, state: FSMContext):
    await state.finish()
    try:
        user = Essay.select().where(Essay.u_id == msg.from_user.id)[-1]
        user.delete_instance()
    except:
        pass
    await msg.answer("Вы отменили действие", reply_markup=ReplyKeyboardRemove())


@dp.message_handler(commands=['write_essay'])
async def command_help(msg: types.Message):
    try:
        user = Essay.select().where(Essay.u_id == msg.from_user.id)
        user.delete_instance()
    except:
        pass
    user = Essay.create(u_id=msg.from_user.id, data="", type="", form="", prompt="", style="", theme="", rettype="Текст")
    user.save()
    await msg.answer("Выберите тип работы", reply_markup=estype_kb)
    await Write.state1.set()


@dp.message_handler(state=Write.state1)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state2.set()
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.type = msg.text
    user.save()
    if msg.text == "Сочинение":
        await msg.answer("Выберите, вид сочинения", reply_markup=kind_kb_1)
    else:
        await msg.answer("Выберите, вид изложения или отправьте свой(пример: сжатое объяснительное)", reply_markup=kind_kb_2)


@dp.message_handler(state=Write.state2)
async def type_handler(msg: types.Message, state: FSMContext):
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.form = msg.text
    user.save()
    if user.type == "Сочинение":
        await Write.state3.set()
        await msg.answer("Отправьте тему работы, если она есть", reply_markup=no_kb)
    else:
        await Write.state0.set()
        await msg.answer("Выберите стиль речи", reply_markup=style_kb)

@dp.message_handler(state=Write.state3)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state0.set()
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.theme = msg.text
    user.save()
    await msg.answer("Выберите стиль речи", reply_markup=style_kb)


@dp.message_handler(state=Write.state0)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state4.set()
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.style = msg.text
    user.save()
    await msg.answer("Выберите, в каком формате хотите получить сочинение", reply_markup=ret_kb)

@dp.message_handler(state=Write.state4)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state5.set()
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.rettype = msg.text
    user.save()
    await msg.answer("Отправьте план работы или уточнения, если они есть(в любом формате)",
                     reply_markup=no_kb)

# plan

@dp.message_handler(state=Write.state5, text="Нет")
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state6.set()
    await msg.answer(
        "Теперь отпрвьте материал, который будет использоваться для работы, если он нужен(фото картины для ее описания, книга или текст в любом формате).",
        reply_markup=ready_kb)

@dp.message_handler(state=Write.state5, content_types=types.ContentTypes.TEXT)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state6.set()
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.prompt = f'{msg.text}'
    user.save()
    await msg.answer(
        "Теперь отправьте материал, который будет использоваться для работы, если он нужен(фото картины для ее описания, книга или текст в любом формате). Если вам нужна книга, попробуйте ввести ее название, возможно, она есть в нашей библиотеке.",
        reply_markup=ready_kb)

@dp.message_handler(state=Write.state5, content_types=types.ContentTypes.PHOTO)
async def type_handler(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, пока фото обработается")
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    photo = msg.photo[-1]
    file_id = photo.file_id
    file = await bot.get_file(file_id)
    downloaded_file = await bot.download_file(file.file_path)
    encoded_image = base64.b64encode(downloaded_file.getvalue()).decode('utf-8')
    prompt = [
            {"role": "system",
             "content": "это фото плана и(или) уточнений работы, которую ты будешь делать далее, переведи план в текст, никак не комментируя это, товй ответ должен сожержать только текст плана.", },
            {"role": "user", "content": [{
                "type": "image_url",
                "image_url":
                    {
                        "url": f"data:image/jpeg;base64,{encoded_image}"
                    }
            }]}
        ]
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=prompt
    )
    text = response.choices[0].message.content
    user.prompt = text
    user.save()



    await Write.state6.set()
    await m.delete()
    await msg.answer(
        "Теперь отпрвьте материал, который будет использоваться для работы, если он нужен(фото картины для ее описания, книга или текст в любом формате). Если вам нужна книга, попробуйте ввести ее название, возможно, она есть в нашей библиотеке.",
        reply_markup=ready_kb)


@dp.message_handler(state=Write.state5, content_types=types.ContentTypes.DOCUMENT)
async def type_handler(msg: types.Message, state: FSMContext):
    await Write.state6.set()
    m = await msg.answer("подождите, пока файл будет загружен")
    doc = await msg.document.get_file()
    path = os.path.join("documents", f'{msg.from_user.id}.txt')
    await msg.document.download(destination_file=path)
    parsed = parser.from_file(path)
    text = parsed["content"]
    await m.delete()
    os.remove(path)


    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.prompt = text
    user.save()
    await msg.answer(
        "Теперь отпрвьте материал, который будет использоваться для работы, если он нужен(фото картины для ее описания, книга или текст в любом формате). Если вам нужна книга, попробуйте ввести ее название, возможно, она есть в нашей библиотеке.",
        reply_markup=ready_kb)

# material

@dp.message_handler(state=Write.state6, text=["Нет", "Готово"])
async def type_handler(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, запрос обрабатывается")
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    prompt = user.prompt
    if len(user.data) == 0:
        text = f'Ты прилежный ученик, который хорошо пишет {user.type}. Твоя задача - написать {user.type} вида "{user.form}" в стиле речи "{user.style}" на тему "{user.theme}".'
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": text}]
        )
        response_text = response.choices[0].message.content
    else:
        def get_answer(query):
            answer = chain.run(input_documents=db.similarity_search(query), question=query)
            return answer
        user.data = f'{user.data}\n\nПлан работы и (или) уточнения по работе\n{prompt}'

        with open(os.path.join("documents", f'{msg.from_user.id}_all.txt'), "w", encoding="utf-8") as file:
            file.write(user.data)
        doc_loader = TextLoader(os.path.join("documents", f'{msg.from_user.id}_all.txt'), encoding="utf-8")
        document = doc_loader.load()
        text_splitter = CharacterTextSplitter(chunk_size=512, chunk_overlap=0)
        split_docs = text_splitter.split_documents(document)
        # openai_embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        openai_embeddings = HuggingFaceEmbeddings()
        db = Chroma.from_documents(documents=split_docs, embedding=openai_embeddings)
        if user.type == "Сочинение":

            chain = load_qa_chain(ChatOpenAI(model_name="gpt-4o", openai_api_key=OPENAI_API_KEY),
                                  chain_type="map_reduce")
        else:
            chain = load_qa_chain(ChatOpenAI(model_name="gpt-4o", openai_api_key=OPENAI_API_KEY),
                                  chain_type="stuff")
        if user.theme != "Нет" and user.theme != "":
            text = f'Ты прилежный ученик, который хорошо пишет {user.type}. Твоя задача - написать {user.type} вида "{user.form}" в стиле речи "{user.style}" на тему "{user.theme}", используя представленные данные. В качестве доказательств используй цитаты из текста.'
        else:
            text = f'Ты прилежный ученик, который хорошо пишет {user.type}. Твоя задача - написать {user.type} вида "{user.form}" в стиле речи "{user.style}", используя представленные данные. В качестве доказательств используй цитаты из текста.'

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




@dp.message_handler(state=Write.state6, content_types=types.ContentTypes.TEXT)
async def type_handler(msg: types.Message, state: FSMContext):
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    user.data = f'{user.data}\n\n{msg.text}'
    user.save()
    await msg.answer("текст загружен(нажмите 'готово', если на этом все)")

@dp.message_handler(state=Write.state6, content_types=types.ContentTypes.PHOTO)
async def type_handler(msg: types.Message, state: FSMContext):
    m = await msg.answer("подождите, изображение обрабатывается")
    photo = msg.photo[-1]
    file_id = photo.file_id
    file = await bot.get_file(file_id)
    downloaded_file = await bot.download_file(file.file_path)
    encoded_image = base64.b64encode(downloaded_file.getvalue()).decode('utf-8')
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]

    prompt = [
        {"role": "system",
         "content": "Если отправленное тебе фото содержит в основном текст, то выпиши текст с фото, без лишних комментариев,\n а если текста на фото мало или вовсе нет, и на нем что-либо изображено, то опиши изображение максимально подробно, включая описание оттенков и прочих мелких деталей по следующему шаблону:\n'описание прикрепленного изображения:\n[Подробное описание предоставленного изображения]'.", },
        {"role": "user", "content": [{
            "type": "image_url",
            "image_url":
                {
                    "url": f"data:image/jpeg;base64,{encoded_image}"
                }
        }]}
    ]
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=prompt
    )
    text = response.choices[0].message.content
    user.data = f"{user.data}\n\n{text}"
    await m.delete()
    await m.answer("Изображение обработано(нажмите 'готово', если на этом все)")
    user.save()


@dp.message_handler(state=Write.state6, content_types=types.ContentTypes.DOCUMENT)
async def type_handler(msg: types.Message, state: FSMContext):
    user = Essay.select().where(Essay.u_id == msg.from_user.id)[0]
    doc = await msg.document.get_file()
    m = await msg.answer("подождите, пока файл будет загружен")
    suf = Path(doc["file_path"]).suffix
    path = os.path.join("documents", f'{msg.from_user.id}.{suf}')
    await msg.document.download(destination_file=path)
    # if suf == ".pdf":
    #     data = eval(user.data)
    #     images = convert_from_path(path, 50, poppler_path= r'C:\Program Files\poppler-0.68.0\bin')
    #     for image in images:
    #         buffered = BytesIO()
    #         image.save(buffered, format="JPEG")
    #         img_str = buffered.getvalue()
    #         encoded_image = base64.b64encode(img_str).decode('utf-8')
    #         data.append({"role": "system", "content": [{
    #         "type": "image_url",
    #         "image_url":
    #             {
    #                 "url": f"data:image/jpeg;base64,{encoded_image}"
    #             }
    #         }]})
    #     user.data = f'data'
    #     os.remove(path)
    # else:
    parsed = parser.from_file(path)
    text = parsed["content"]
    os.remove(path)
    user.data = f'{user.data}\n\n{text}'
    await m.delete()
    await msg.answer("Файл загружен(Нажмите 'готово', если на этом все)")
    user.save()




