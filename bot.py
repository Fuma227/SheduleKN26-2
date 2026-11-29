import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
import aiohttp

TOKEN = os.getenv("BOT_TOKEN", "")
SCHEDULE_URL = "http://193.189.127.179:5010/time-table/group?type=1"

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Расписание")],
    ],
    resize_keyboard=True,
)

bot = Bot(token=TOKEN)
dp = Dispatcher()


def format_schedule(raw_text: str) -> str:
    raw_text = raw_text.strip()
    if not raw_text:
        return "Сервер вернул пустой ответ."

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return raw_text[:4000]

    pretty = json.dumps(data, ensure_ascii=False, indent=2)
    if len(pretty) > 4000:
        return pretty[:3990] + "\n..."
    return f"📅 Расписание:\n\n{pretty}"


async def fetch_schedule() -> str:
    timeout = aiohttp.ClientTimeout(total=10)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(SCHEDULE_URL) as response:
            if response.status != 200:
                return f"⚠️ Код ответа сервера: {response.status}"
            text = await response.text()
            return format_schedule(text)


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Нажми кнопку «Расписание», чтобы получить данные.",
        reply_markup=keyboard,
    )


@dp.message(F.text == "Расписание")
async def on_schedule_button(message: types.Message):
    msg = await message.answer("⏳ Загружаю расписание...")
    try:
        result = await fetch_schedule()
    except Exception as e:
        result = f"⚠️ Ошибка при запросе: {e}"

    await msg.edit_text(result)


async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN!")
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
