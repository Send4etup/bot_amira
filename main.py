
import logging


import config
from loader import dp
from database import db, UserChats, Chat


from aiogram import Bot, Dispatcher
from aiogram.utils import executor
import logging


async def on_startup(dp):
    logging.info('starting...')
    await dp.bot.set_my_commands(config.COMMANDS)


async def on_shotdown(dp):
    logging.info('ending...')






if __name__ == '__main__':
    from aiogram import executor
    from database import User, Test, Testdone, Testtrain, Talking, Reduce, Essay, Quot, Chat, UserChats

    User.create_table()
    Test.create_table()
    Testdone.create_table()
    Testtrain.create_table()
    Talking.create_table()
    Reduce.create_table()
    Essay.create_table()
    Quot.create_table()
    db.create_tables([Chat, UserChats], safe=True)
    from handlers import *


    executor.start_polling(
        dispatcher=dp,
        skip_updates=True,
        on_startup=on_startup,
        on_shutdown=on_shotdown,
    )