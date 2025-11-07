import logging
import aiosqlite
from aiogram import Bot, Dispatcher, types
from aiogram.filters.command import Command
from config import TOKEN


API_TOKEN = TOKEN

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
# dp.middleware.setup(LoggingMiddleware())

async def create_db():
    async with aiosqlite.connect('tasks.db') as db:
        await db.execute('CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, task TEXT, done BOOLEAN)')
        await db.commit()

async def add_task(task_text: str):
    async with aiosqlite.connect('tasks.db') as db:
        await db.execute('INSERT INTO tasks (task, done) VALUES (?, ?)', (task_text, False))
        await db.commit()

async def done_task(task_id: int):
    async with aiosqlite.connect('tasks.db') as db:
        await db.execute('UPDATE tasks SET done = true WHERE id = ?', (task_id,))
        await db.commit()
    print(f"Done Task - {task_id}")


async def get_tasks():
    async with aiosqlite.connect('tasks.db') as db:
        cursor = await db.execute('SELECT id, task, done FROM tasks')
        tasks = await cursor.fetchall()
        return tasks

async def delete_task(task_id: int):
    async with aiosqlite.connect('tasks.db') as db:
        await db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        await db.commit()

@dp.message(Command('start'))
async def send_welcome(message: types.Message):
    await message.reply(
        "Привет! Я бот для управления задачами.\n"
        "Вот что я могу:\n"
        "/add <задача> - добавить новую задачу\n"
        "/list - показать все задачи\n"
        "/done <номер задачи> - отметить задачу как выполненную\n"
        "/remove <номер задачи> - удалить выполненную задачу"
    )


# Туть
#/add Постирать носки
@dp.message(Command('add'))
async def add_zadacha(message: types.Message):
    text_task = message.text.replace('/add', '').strip()
    if text_task != '':
        await add_task(text_task)
    else:
        await message.reply("неправильно, вот так надо: /add текст")

# Туть
#/list
@dp.message(Command('list'))
async def list_ZOVdach(message: types.Message):
    ls = await get_tasks()
    print(ls)
    complite_ZOVdace = ''
    ne_complite_ZOVdach = ''
    for i in ls:
        if int(i[-1]):
            complite_ZOVdace += f"{i[0]}. {i[1]}\n"
        else:
            ne_complite_ZOVdach += f"{i[0]}. {i[1]}\n"
    await message.reply(f"невыполненые задачи❌:\n{ne_complite_ZOVdach}\nвыполненые задачи✅\n{complite_ZOVdace}")

@dp.message(Command('done'))
async def delit_delo(message: types.Message):
    id = message.text.replace('/done', '').strip()
    if id != '':
        await done_task(int(id))
    else:
        await message.reply("после команды надо добавить номер задачи")



@dp.message(Command('remove'))
async def delit_delo(message: types.Message):
    id = message.text.replace('/remove', '').strip()
    print(id)
    if id != '':
        await delete_task(int(id))
    else:
        await message.reply("после команды надо добавить номер задачи")




if __name__ == '__main__':
    import asyncio
    loop = asyncio.get_event_loop()
    loop.run_until_complete(create_db())
    asyncio.run(dp.start_polling(bot, skip_updates=True))