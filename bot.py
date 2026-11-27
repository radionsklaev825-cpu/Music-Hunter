
import asyncio
import os
import tempfile

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from shazamio import Shazam

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()
shazam = Shazam()


@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "🎵 Music Hunter\n\n"
        "Я умею:\n"
        "🔎 Искать песни по названию\n"
        "🎤 Распознавать музыку по аудио\n\n"
        "Отправь название песни или аудио!"
    )


@dp.message(F.text)
async def search_music(message: types.Message):
    query = message.text.strip()

    if query.startswith("/"):
        return

    await message.answer(f"🔎 Ищу: {query}")

    try:
        result = await shazam.search_track(query)

        tracks = result.get("tracks", {}).get("hits", [])

        if not tracks:
            await message.answer("❌ Песня не найдена.")
            return

        track = tracks[0]["track"]

        await message.answer(
            f"🎵 {track['title']}\n"
            f"👤 {track['subtitle']}\n\n"
            "Найдено через Shazam!"
        )

    except Exception as e:
        await message.answer(f"Ошибка поиска: {e}")


@dp.message(F.audio | F.voice)
async def recognize_music(message: types.Message):
    status = await message.answer("🎧 Распознаю музыку...")

    file_id = (
        message.audio.file_id
        if message.audio
        else message.voice.file_id
    )

    try:
        telegram_file = await bot.get_file(file_id)

        with tempfile.NamedTemporaryFile(
            suffix=".audio",
            delete=False
        ) as temp:
            await bot.download_file(
                telegram_file.file_path,
                destination=temp.name
            )
            temp_path = temp.name

        try:
            result = await shazam.recognize(temp_path)
        finally:
            os.remove(temp_path)

        track = result.get("track")

        if not track:
            await status.edit_text("❌ Не удалось распознать песню.")
            return

        await status.edit_text(
            f"🎵 {track['title']}\n"
            f"👤 {track['subtitle']}\n\n"
            "✅ Музыка распознана!"
        )

    except Exception as e:
        await status.edit_text(f"Ошибка распознавания: {e}")


async def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN не найден!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
