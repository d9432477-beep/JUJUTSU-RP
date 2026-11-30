
import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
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
        "Добро пожаловать в альтернативную вселенную "
        "Магической битвы!\n\n"
        "Выбери персонажа:\n"
        "1. Сатору Годжо\n"
        "2. Рёмен Сукуна\n"
        "3. Юдзи Итадори\n"
        "4. Создать своего героя"
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    await bot.set_webhook(os.getenv("WEBHOOK_URL"))
    yield
    await bot.delete_webhook()
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.post("/webhook")
async def webhook(update: dict):
    telegram_update = types.Update.model_validate(
        update, context={"bot": bot}
    )
    await dp.feed_update(bot, telegram_update)
    return {"ok": True}

@app.get("/")
async def home():
    return {"status": "JUJUTSU RP is running"}

