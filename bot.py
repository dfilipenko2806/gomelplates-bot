import os
import re
import asyncio
import psycopg2
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def normalize_plate(plate: str):
    plate = plate.upper().strip()

    # Убираем лишние пробелы
    plate = re.sub(r"\s+", " ", plate)

    # Превращаем
    # 8226 KX -3
    # 8226KX3
    # 8226 kx-3
    # в
    # 8226 KX-3

    plate = plate.replace(" -", "-")
    plate = plate.replace("- ", "-")

    match = re.match(r"(\d{4})\s*([A-ZА-Я]{2})\s*-?\s*(\d)", plate)

    if match:
        return f"{match.group(1)} {match.group(2)}-{match.group(3)}"

    return plate


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "🚗 Отправь автомобильный номер.\n\n"
        "Например:\n"
        "8226 KX-3"
    )


@dp.message(F.text)
async def check_plate(message: Message):

    plate = normalize_plate(message.text)

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT plate FROM plates WHERE plate=%s",
        (plate,)
    )

    result = cur.fetchone()

    if result:

        await message.answer(
            f"❌ Номер {plate} уже есть в базе."
        )

    else:

        cur.execute(
            "INSERT INTO plates (plate) VALUES (%s)",
            (plate,)
        )

        conn.commit()

        await message.answer(
            f"✅ Номер {plate} добавлен в базу."
        )

    cur.close()
    conn.close()


async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())