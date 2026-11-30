import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from openai import AsyncOpenAI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

ai = (
    AsyncOpenAI(
        api_key=GROQ_API_KEY,
        base_url="https://api.groq.com/openai/v1"
    )
    if GROQ_API_KEY else None
)

chat_memory = {}

SYSTEM_PROMPT = """
Ты — игровой мастер JUJUTSU RP по вселенной Магической битвы.

Это альтернативная вселенная.

Правила:
1. Игрок полностью управляет своим персонажем.
2. Не придумывай действия и реплики за персонажа игрока.
3. Ты управляешь NPC, врагами и окружающим миром.
4. Описывай события атмосферно и подробно.
5. Учитывай последствия решений, ранения и отношения.
6. Сохраняй характеры известных персонажей.
7. Не решай за игрока, что он делает дальше.
8. Завершай ответ ситуацией, на которую игрок может отреагировать.
"""

@dp.message(CommandStart())
async def start(message: types.Message):
    chat_memory[message.chat.id] = []

    await message.answer(
        "⚡ JUJUTSU RP ⚡\n\n"
        "Добро пожаловать в альтернативную вселенную "
        "Магической битвы!\n\n"
        "Выбери своего персонажа:\n\n"
        "1. Сатору Годжо\n"
        "2. Рёмен Сукуна\n"
        "3. Юдзи Итадори\n"
        "4. Мегуми Фушигуро\n"
        "5. Юта Оккоцу\n"
        "6. Создать собственного персонажа\n\n"
        "Напиши свой выбор."
    )

@dp.message(Command("reset"))
async def reset(message: types.Message):
    chat_memory[message.chat.id] = []
    await message.answer("История диалога сброшена. Начнём заново!")

@dp.message(F.text)
async def roleplay(message: types.Message):
    if message.text.startswith("/"):
        return

    if ai is None:
        await message.answer(
            "ИИ пока не подключён. Добавь GROQ_API_KEY "
            "в Render → Environment."
        )
        return

    chat_id = message.chat.id

    if chat_id not in chat_memory:
        chat_memory[chat_id] = []

    chat_memory[chat_id].append({
        "role": "user",
        "content": message.text
    })

    chat_memory[chat_id] = chat_memory[chat_id][-20:]

    try:
        response = await ai.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *chat_memory[chat_id]
            ],
            temperature=0.8,
            max_tokens=1200
        )

        answer = response.choices[0].message.content

        if not answer:
            answer = "Мастер временно не может ответить. Попробуй ещё раз."

        chat_memory[chat_id].append({
            "role": "assistant",
            "content": answer
        })

        await message.answer(answer)

    except Exception:
        logger.exception("Groq request failed")
        await message.answer(
            "Ошибка ИИ. Проверь Groq API Key и попробуй ещё раз."
        )

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not RENDER_URL:
        raise RuntimeError("RENDER_EXTERNAL_URL is missing")

    await bot.set_webhook(url=f"{RENDER_URL}/webhook")
    logger.info("JUJUTSU RP webhook configured")

    yield

    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def home():
    return {"status": "JUJUTSU RP is running"}

@app.post("/webhook")
async def webhook(request: Request):
    try:
        data = await request.json()
        update = types.Update.model_validate(
            data,
            context={"bot": bot}
        )
        await dp.feed_update(bot, update)
        return {"ok": True}

    except Exception:
        logger.exception("Webhook processing failed")
        raise HTTPException(status_code=400, detail="Invalid update")