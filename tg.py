import json
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from datetime import datetime

BOT_TOKEN = ""
JSON_FILE = "appointments.json"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def load_data():
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        logger.error("Ошибка чтения JSON файла")
        return {}


def save_data(data):
    try:
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Ошибка сохранения данных: {e}")


@dp.message(Command("start"))
async def start(message: types.Message):
    text = """Бот для записи к зубному врачу

Команды:
/start - показать это сообщение
/new - записаться на прием
/list - мои записи
/cancel - отменить запись"""
    await message.answer(text)


@dp.message(Command("new"))
async def new_appointment(message: types.Message):
    try:
        user_id = str(message.from_user.id)
        data = load_data()

        appointment = {
            "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "user": message.from_user.full_name
        }

        if user_id not in data:
            data[user_id] = []

        data[user_id].append(appointment)
        save_data(data)

        await message.answer(f"Запись создана!\nДата: {appointment['date']}")
    except Exception as e:
        logger.error(f"Ошибка в new_appointment: {e}")
        await message.answer("Произошла ошибка при создании записи")


@dp.message(Command("list"))
async def list_appointments(message: types.Message):
    try:
        user_id = str(message.from_user.id)
        data = load_data()

        if user_id not in data or not data[user_id]:
            await message.answer("У вас нет записей")
            return

        text = "Ваши записи:\n\n"
        for i, app in enumerate(data[user_id], 1):
            text += f"{i}. {app['date']}\n"

        await message.answer(text)
    except Exception as e:
        logger.error(f"Ошибка в list_appointments: {e}")
        await message.answer("Произошла ошибка при получении списка записей")


@dp.message(Command("cancel"))
async def cancel_appointment(message: types.Message):
    try:
        user_id = str(message.from_user.id)
        data = load_data()

        if user_id not in data or not data[user_id]:
            await message.answer("У вас нет записей для отмены")
            return

        canceled = data[user_id].pop()
        save_data(data)

        await message.answer(f"Запись отменена:\n{canceled['date']}")
    except Exception as e:
        logger.error(f"Ошибка в cancel_appointment: {e}")
        await message.answer("Произошла ошибка при отмене записи")


async def main():
    try:
        logger.info("Бот запущен...")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка в главной функции: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")