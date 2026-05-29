import asyncio
from bot.services.stickers import STICKERS


async def send_game_result(message, round_data):
    # Хід гравця
    await message.reply_text("🎮 Твій хід:")
    await message.reply_sticker(STICKERS[round_data["user_choice"]])

    # Затримка
    await message.reply_text("⏳ Обираємо суперника...")
    await asyncio.sleep(1.2)

    # Хід бота
    await message.reply_text("🤖 Хід бота:")
    await message.reply_sticker(STICKERS[round_data["bot_choice"]])

    await asyncio.sleep(0.5)

    # Результат
    if round_data["result"] == "win":
        await message.reply_sticker(STICKERS["win"])
        await message.reply_text("🎉 Виграш! Покажи це продавцю")
    else:
        await message.reply_sticker(STICKERS["lose"])
        await message.reply_text("🙂 Спробуй ще раз наступного разу")