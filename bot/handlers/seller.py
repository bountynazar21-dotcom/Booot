import random

from telegram import Update
from telegram.ext import ContextTypes

from bot.services.roles import is_seller, is_admin
from database.models import create_code


# 🔥 5-значний код
def generate_code() -> str:
    return str(random.randint(10000, 99999))


async def make_code_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not (is_seller(user.id) or is_admin(user.id)):
        await message.reply_text("⛔ Команда тільки для продавця або адміна.")
        return

    code = generate_code()

    try:
        create_code(code, user.id)
    except Exception:
        await message.reply_text("⚠️ Не вдалося створити код. Спробуй ще раз.")
        return

    await message.reply_text(
        f"🎟 Одноразовий код:\n\n`{code}`",
        parse_mode="Markdown",
    )


async def make_codes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not (is_seller(user.id) or is_admin(user.id)):
        await message.reply_text("⛔ Команда тільки для продавця або адміна.")
        return

    if not context.args:
        await message.reply_text("Формат: /make_codes <кількість>")
        return

    try:
        amount = int(context.args[0])
    except ValueError:
        await message.reply_text("⛔ Кількість має бути числом.")
        return

    if amount < 1 or amount > 50:
        await message.reply_text("⛔ Можна створити від 1 до 50 кодів.")
        return

    created_codes = []
    attempts = 0

    while len(created_codes) < amount and attempts < amount * 10:
        attempts += 1
        code = generate_code()
        try:
            create_code(code, user.id)
            created_codes.append(code)
        except Exception:
            continue

    if not created_codes:
        await message.reply_text("⚠️ Не вдалося створити коди.")
        return

    text = "🎟 Коди:\n\n" + "\n".join(f"`{code}`" for code in created_codes)

    await message.reply_text(text, parse_mode="Markdown")