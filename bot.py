
import asyncio
import os

from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🔎 Найти песню",
            callback_data="search"
        )]
    ])

    await message.answer(
        "🎵 Добро пожаловать в Music Hunter!\n\n"
        "Я помогу найти музыку по названию и исполнителю.",
        reply_markup=keyboard
    )


@dp.callback_query(lambda c: c.data == "search")
async def search(callback: types.CallbackQuery):
    await callback.message.answer(
        "✍️ Напиши название песни и исполнителя.\n\n"
        "Например: The Weeknd - Starboy"
    )
    await callback.answer()


@dp.message()
async def find_music(message: types.Message):
    query = message.text

    if not query:
        return

    await message.answer(
        f"🔎 Ищу музыку: {query}\n\n"
        "Музыкальный поиск скоро будет подключён!"
    )


async def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN не найден!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
