from peewee import *


from dotenv import load_dotenv


from langchain.document_loaders import TextLoader, DirectoryLoader

from langchain.text_splitter import CharacterTextSplitter

from langchain.embeddings import OpenAIEmbeddings

from langchain.vectorstores import Chroma

from chromadb.config import Settings

from langchain.chains import RetrievalQAWithSourcesChain

from langchain.chat_models import ChatOpenAI

import os


db = SqliteDatabase('Bot.db')


class User(Model):
    id = IntegerField()
    subs = IntegerField()
    status = CharField()
    name = CharField()
    clas = CharField

    class Meta:
        database = db


class Test(Model):
    type = CharField()
    id = IntegerField()
    u_id = IntegerField()
    theme = CharField()
    count = IntegerField()
    test = CharField()

    class Meta:
        database = db


class Testdone(Model):
    id = IntegerField()
    u_id = IntegerField()
    answer = CharField()
    slist = CharField()
    result = IntegerField()
    max = IntegerField()
    class Meta:
        database = db

class Testtrain(Model):
    type = CharField()
    u_id = IntegerField()
    answer = CharField()
    slist = CharField()
    test = CharField()
    result = IntegerField()
    max = IntegerField()
    theme = CharField()
    count = IntegerField()
    class Meta:
        database = db

class Talking(Model):
    u_id = IntegerField()
    data = CharField()
    class Meta:
        database = db

class Reduce(Model):
    u_id = IntegerField()
    data = CharField()
    type = CharField()
    lvl = CharField()
    rettype = CharField()
    class Meta:
        database = db


class Essay(Model):
    u_id = IntegerField()
    data = CharField()
    type = CharField()
    form = CharField()
    theme = CharField()
    style = CharField()
    prompt = CharField()
    rettype = CharField()
    class Meta:
        database = db


class Quot(Model):
    u_id = IntegerField()
    data = CharField()
    plan = CharField()
    rettype = CharField()
    class Meta:
        database = db

class BaseModel(Model):
    class Meta:
        database = db

class Chat(BaseModel):
    id = AutoField()
    message_history = TextField()

class UserChats(BaseModel):
    user_id = IntegerField()
    chat_ids = TextField()



