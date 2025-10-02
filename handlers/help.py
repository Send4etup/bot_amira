
from loader import dp
from aiogram import types
from database import User


@dp.message_handler(commands=['help'])
async def command_help(msg: types.Message):
    u = User.select().where(User.id == msg.from_user.id)[0]
    if u.status == 'учитель':
        await msg.answer('список команд:\n'
                         'Составление контрольных, тестов (/create_task)\n'
                         'Проверка отсканированных тестов (/check_task)\n'
                         'Генерация учебных материалов (/generate_edu_material)\n'
                         'Генерация презентации с темой урока (/generate_presentation)\n'
                         'Обучение промтингу. Как использовать бот на 100% (/edu)\n'
                         'Общение с нейросетью (/talk)')
    else:
        await msg.answer('список команд:\n'
                         'Решение контрольных, тестов (/solving_tasks)\n'
                         'Обьяснить тему (/edu_topic)\n'
                         'Написать работу (эссе, сочинение и тп) (/write_essay)\n'
                         'Генерация презентации (/generate_presentation)\n'
                         'Написать конспект, сделать выжимку (/reduce)\n'
                         'Обучение промтингу. Как использовать бот на 100% (/edu)\n'
                         'Сделать прикольный мем (/create_mem)\n'
                         'Пообщаться (/talk)\n'
                         'Сделать проект (/project)\n'
                         'тренировка в решении заданий(/training)\n'
                         'Общение с нейросетью (/talk)')