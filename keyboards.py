from aiogram.types import ReplyKeyboardRemove, \
    ReplyKeyboardMarkup, KeyboardButton, \
    InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.callback_data import CallbackData

Choose_kb = ReplyKeyboardMarkup()
Choose_kb.add(KeyboardButton('Ученик'), KeyboardButton('Учитель'))
exit_kb = ReplyKeyboardMarkup()
exit_kb.add(KeyboardButton('Отмена'))

type_kb = ReplyKeyboardMarkup()
type_kb.add(KeyboardButton('тест'), KeyboardButton('самостоятельная'), KeyboardButton('контрольная')).add(KeyboardButton('Отмена'))

stop_kb = ReplyKeyboardMarkup()
stop_kb.add(KeyboardButton('Завершить'))

red_kb = ReplyKeyboardMarkup()
red_kb.add(KeyboardButton("Сжать")).add(KeyboardButton("Отмена"))

redtype_kb = ReplyKeyboardMarkup()
redtype_kb.add(KeyboardButton("Сделать конспект")).add(KeyboardButton("Узнать основную информацию")).add(KeyboardButton("Отмена"))

ret_kb = ReplyKeyboardMarkup()
ret_kb.add(KeyboardButton("текст")).add(KeyboardButton("word")).add(KeyboardButton("txt")).add(KeyboardButton("Отмена"))

estype_kb = ReplyKeyboardMarkup()
estype_kb.add(KeyboardButton("Сочинение")).add(KeyboardButton("Изложение")).add(KeyboardButton("Отмена"))

kind_kb_1 = ReplyKeyboardMarkup()
kind_kb_1.add(KeyboardButton("Рассуждение")).add(KeyboardButton("Повествование")).add(KeyboardButton("Описание")).add(KeyboardButton("Отмена"))

kind_kb_2 = ReplyKeyboardMarkup()
kind_kb_2.add(KeyboardButton("Сжатое")).add(KeyboardButton("Подробное")).add(KeyboardButton("Отмена"))

style_kb = ReplyKeyboardMarkup()
style_kb.add(KeyboardButton("разговорный")).add(KeyboardButton("художественный")).add(KeyboardButton("научный")).add(KeyboardButton("публицистический")).add(KeyboardButton("официально-деловой")).add(KeyboardButton("Отмена"))

no_kb = ReplyKeyboardMarkup()
no_kb.add(KeyboardButton("Нет")).add(KeyboardButton("Отмена"))

ready_kb = ReplyKeyboardMarkup()
ready_kb.add(KeyboardButton("Готово")).add(KeyboardButton("Нет")).add(KeyboardButton("Отмена"))

rereg_kb = ReplyKeyboardMarkup()
rereg_kb.add(KeyboardButton("Да")).add(KeyboardButton("Нет"))

r_kb2 = ReplyKeyboardMarkup()
r_kb2.add(KeyboardButton("Готово")).add(KeyboardButton("Отмена"))

