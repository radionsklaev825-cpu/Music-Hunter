
import asyncio
import os
import tempfile
from pathlib import Path

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from shazamio import Shazam

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

shazam_client = None


# Главное меню
@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "🎵 MUSIC HUNTER\n\n"
        "Я помогу тебе найти музыку!\n\n"
        "🔎 Поиск по названию и исполнителю\n"
        "🎤 Распознавание музыки по аудио\n\n"
        "Напиши название песни или отправь аудио!"
    )


# Поиск по названию
@dp.message(F.text)
async def search_music(message: types.Message):
    query = message.text.strip()

    if query.startswith("/"):
        return

    status = await message.answer(
        f"🔎 Ищу музыку: {query}..."
    )

    try:
        tracks = await shazam_client.search_tracks_via_itunes(
            query,
            limit=5
        )

        if not tracks:
            await status.edit_text(
                "❌ Ничего не найдено. Попробуй другой запрос."
            )
            return

        result = "🎵 РЕЗУЛЬТАТЫ ПОИСКА\n\n"

        for number, track in enumerate(tracks, 1):
            result += (
                f"{number}. 🎵 {track.title}\n"
                f"   👤 {track.subtitle}\n\n"
            )

        await status.edit_text(result)

    except Exception as error:
        print(f"Search error: {error}")
        await status.edit_text(
            "⚠️ Ошибка поиска. Попробуй ещё раз."
        )


# Распознавание аудио
@dp.message(F.audio | F.voice | F.document)
async def recognize_music(message: types.Message):

    global shazam_client

    audio_file = (
        message.audio
        or message.voice
        or message.document
    )

    if not audio_file:
        return

    if message.document:
        mime = message.document.mime_type or ""
        if not mime.startswith("audio/"):
            await message.answer(
                "❌ Отправь именно аудиофайл."
            )
            return

    status = await message.answer(
        "🎧 Слушаю и распознаю музыку..."
    )

    temp_path = None

    try:
        telegram_file = await bot.get_file(
            audio_file.file_id
        )

        suffix = (
            Path(getattr(audio_file, "file_name", "") or "").suffix
            or Path(telegram_file.file_path).suffix
            or ".audio"
        )

        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False
        ) as temp:
            temp_path = temp.name

        await bot.download_file(
            telegram_file.file_path,
            destination=temp_path
        )

        result = await shazam_client.recognize(
            temp_path
        )

        track = result.track

        if not track:
            await status.edit_text(
                "❌ Не удалось определить песню.\n"
                "Попробуй отправить другой фрагмент."
            )
            return

        await status.edit_text(
            "✅ МУЗЫКА РАСПОЗНАНА!\n\n"
            f"🎵 Название: {track.title}\n"
            f"👤 Исполнитель: {track.subtitle}"
        )

    except Exception as error:
        print(f"Recognition error: {error}")
        await status.edit_text(
            "⚠️ Ошибка распознавания.\n"
            "Попробуй отправить аудио ещё раз."
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# Запуск бота
async def main():

    global shazam_client

    if not TOKEN:
        raise ValueError("BOT_TOKEN не найден!")

    async with Shazam() as client:
        shazam_client = client

        print("Music Hunter запущен!")

        await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        asyncio.run(bot.session.close())
