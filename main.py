
import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from openai import AsyncOpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai = AsyncOpenAI(api_key=OPENAI_API_KEY)

@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "⚡ JUJUTSU RP ⚡\n\n"
        "Добро пожаловать в мир магов!\n\n"
        "Выбери персонажа:\n"
        "1. Сатору Годжо\n"
        "2. Рёмен Сукуна\n"
        "3. Юдзи Итадори\n"
        "4. Создать своего героя\n\n"
        "Напиши номер персонажа."
    )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
