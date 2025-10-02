import os

import openai
from aiogram import types
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI


from langchain.text_splitter import CharacterTextSplitter

from langchain.embeddings import OpenAIEmbeddings

from langchain.vectorstores import Chroma


from langchain.chains import RetrievalQAWithSourcesChain

from langchain.chat_models import ChatOpenAI

import os

load_dotenv(find_dotenv())


TOKEN = os.getenv('TOKEN')

NGROK = os.getenv('NGROK', '')

openai.api_key = os.getenv('OPENAI_API_KEY')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# настройки webhook
# WEBHOOK_PATH = ''
# WEBHOOK_URL = f'{NGROK}{WEBHOOK_PATH}'

# настройки веб сервера
# WEBAPP_HOST = '127.0.0.1'  # or ip
# WEBAPP_PORT = 8000


if not TOKEN:
    exit('Error: no token provided')


COMMANDS = [
            types.BotCommand('help', 'список команд')
        ]

