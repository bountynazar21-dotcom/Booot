from telegram import Update
from telegram.ext import ContextTypes

from config import CHANNEL_USERNAME
from bot.keyboards.inline import game_keyboard, subscribe_keyboard
from bot.services.game_flow import send_game_result
from bot.services.prize_logic import build_round
from bot.services.subscription import is_user_subscribed
from database.models import (
    add_registration,
    create_play,
    get_code,
    get_user,
    has_user_won,
    set_user_code,
    set_user_subscription,
)

VALID_CHOICES = {"rock", "paper", "scissors"}


async def customer_code_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    user = update.effective_user

    if not message or not user:
        return

    text = (message.text or "").strip().upper()

    if not text or text.startswith("/"):
        return

    user_row = get_user(user.id)
    if not user_row:
        await message.reply_text("⚠️ Спробуй ще раз через /start.")
        return

    if "role" in user_row.keys() and user_row["role"] != "customer":
        return

    if has_user_won(user.id):
        await message.reply_text(
            "🏆 Ти вже виграв подарунок.\n\n"
            "Повторна участь після перемоги недоступна."
        )
        return

    code_row = get_code(text)
    if not code_row:
        await message.reply_text("⛔ Код не знайдено.")
        return

    set_user_code(user.id, text)

    add_registration(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        game_code=text,
    )

    await message.reply_text(
        "✅ Код прийнято!\n\nПідпишись на канал і починай гру:",
        reply_markup=subscribe_keyboard(CHANNEL_USERNAME),
    )


async def check_subscription_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user

    if not query or not user:
        return

    await query.answer()

    if has_user_won(user.id):
        await query.message.reply_text(
            "🏆 Ти вже виграв подарунок.\n\n"
            "Повторна участь після перемоги недоступна."
        )
        return

    subscribed = await is_user_subscribed(context.bot, CHANNEL_USERNAME, user.id)

    if not subscribed:
        await query.message.reply_text(
            "⛔ Підписку не знайдено. Підпишись і спробуй ще раз.",
            reply_markup=subscribe_keyboard(CHANNEL_USERNAME),
        )
        return

    set_user_subscription(user.id, True)

    await query.message.reply_text(
        "🎮 Підписку підтверджено!\n\nОбери хід:",
        reply_markup=game_keyboard(),
    )


async def play_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = update.effective_user

    if not query or not user:
        return

    await query.answer()

    if has_user_won(user.id):
        await query.message.reply_text(
            "🏆 Ти вже виграв подарунок.\n\n"
            "Повторна участь після перемоги недоступна."
        )
        return

    data = query.data or ""
    if not data.startswith("play:"):
        return

    user_choice = data.split(":", 1)[1]
    if user_choice not in VALID_CHOICES:
        await query.message.reply_text("⛔ Некоректний вибір.")
        return

    user_row = get_user(user.id)
    if not user_row:
        await query.message.reply_text("⚠️ Спробуй ще раз через /start.")
        return

    if not user_row["last_code"]:
        await query.message.reply_text("⛔ Спочатку введи код.")
        return

    if "is_subscribed" in user_row.keys() and user_row["is_subscribed"] != 1:
        await query.message.reply_text("⛔ Спочатку підтвердь підписку.")
        return

    code_row = get_code(user_row["last_code"])
    if not code_row:
        await query.message.reply_text("⛔ Код недійсний.")
        return

    round_data = build_round(user_choice)
    result = round_data["result"]

    create_play(
        telegram_id=user.id,
        code=user_row["last_code"],
        player_choice=round_data["user_choice"],
        bot_choice=round_data["bot_choice"],
        result=result,
    )

    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass

    await send_game_result(
        message=query.message,
        round_data=round_data,
        user=user,
        bot=context.bot,
        game_code=user_row["last_code"],
    )