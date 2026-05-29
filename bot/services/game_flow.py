import asyncio
from telegram.error import BadRequest

from config import ADMIN_IDS
from bot.services.gifs import GIFS
from database.models import (
    get_code,
    get_user,
    reserve_prize,
)


PRIZE_NAME = "Подарунок"
LOW_STOCK_LIMIT = 5


async def safe_send_animation(message, animation_key, caption_text):
    try:
        with open(GIFS[animation_key], "rb") as video:
            await message.reply_animation(
                animation=video,
                caption=caption_text,
            )
    except FileNotFoundError:
        await message.reply_text(f"⚠️ Файл не знайдено: {GIFS[animation_key]}")
    except BadRequest:
        await message.reply_text(caption_text)


async def notify_admins(bot, text):
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(chat_id=admin_id, text=text)
        except Exception:
            pass


def get_seller_name_by_game_code(game_code):
    code_row = get_code(game_code)

    if not code_row:
        return "невідомо"

    if not code_row["created_by"]:
        return "невідомо"

    seller = get_user(code_row["created_by"])

    if not seller:
        return str(code_row["created_by"])

    return seller["first_name"] or str(code_row["created_by"])


async def send_game_result(message, round_data, user, bot, game_code):
    user_choice = round_data["user_choice"]
    bot_choice = round_data["bot_choice"]
    result = round_data["result"]

    await message.reply_text("🥊 Бій починається...")
    await asyncio.sleep(0.5)

    await safe_send_animation(
        message,
        user_choice,
        f"🎯 Ти обрав: {round_data['user_choice_label']}",
    )
    await asyncio.sleep(0.8)

    await message.reply_text("⏳ Суперник думає...")
    await asyncio.sleep(0.8)

    await safe_send_animation(
        message,
        bot_choice,
        f"🤖 Бот обрав: {round_data['bot_choice_label']}",
    )
    await asyncio.sleep(0.7)

    await message.reply_text("💥 УДАР!")
    await asyncio.sleep(0.5)

    if result == "win":
        await safe_send_animation(message, "win", "🏆 Перемога!")

        prize = reserve_prize(PRIZE_NAME, user.id)
        username = f"@{user.username}" if user.username else "без username"
        seller_name = get_seller_name_by_game_code(game_code)

        if not prize:
            await notify_admins(
                bot,
                (
                    "🚨 УВАГА!\n\n"
                    "🎁 Подарунки закінчились.\n\n"
                    "Новий переможець не зміг отримати подарунок.\n\n"
                    f"👤 Клієнт ID: {user.id}\n"
                    f"📛 Username: {username}\n"
                    f"🎟 Код гри: {game_code}\n"
                    f"🧑‍💼 Продавець: {seller_name}\n\n"
                    "Поповни залишок командою:\n"
                    "/add_prize <кількість>"
                ),
            )

            await message.reply_text(
                "🏆 Перемога!\n\n"
                "Але подарунки тимчасово закінчились.\n"
                "Звернись до продавця."
            )
            return

        await message.reply_text(
            "🏁 Бій завершено\n\n"
            "🎉 Вітаю з перемогою!\n\n"
            "🎁 Твій подарунок зарезервовано.\n"
            "Покажи це повідомлення продавцю."
        )

        await notify_admins(
            bot,
            (
                "🏆 Новий переможець!\n\n"
                f"👤 Клієнт ID: {user.id}\n"
                f"📛 Username: {username}\n"
                f"🎟 Код гри: {game_code}\n"
                f"🧑‍💼 Продавець: {seller_name}\n"
                f"🎁 Подарунок: {PRIZE_NAME}\n"
                f"📦 Залишок: {prize['stock']}"
            ),
        )

        if prize["stock"] <= LOW_STOCK_LIMIT:
            await notify_admins(
                bot,
                (
                    "⚠️ Залишилось мало подарунків!\n\n"
                    f"📦 Поточний залишок: {prize['stock']} шт.\n\n"
                    "Поповни залишок командою:\n"
                    "/add_prize <кількість>"
                ),
            )

    else:
        await safe_send_animation(message, "lose", "😿 Програш.")
        await message.reply_text("🏁 Бій завершено\n\n😿 Цього разу програш.")

    await asyncio.sleep(0.5)