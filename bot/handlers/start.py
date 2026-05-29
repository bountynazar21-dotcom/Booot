from telegram import Update
from telegram.ext import ContextTypes

from bot.services.roles import get_role
from database.models import create_or_update_user


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not user or not update.message:
        return

    create_or_update_user(
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
    )

    role = get_role(user.id)

    # ================= ADMIN =================

    if role == "admin":
        text = (
            "👋 Вітаю, адмін.\n\n"

            "📊 Управління:\n"
            "/stats — статистика гри\n"
            "/chance — поточний шанс виграшу\n"
            "/set_chance <число> — змінити шанс\n\n"

            "👥 Продавці:\n"
            "/add_seller <id> <імʼя>\n"
            "/add_sellers id:імʼя,id:імʼя\n"
            "/remove_seller <id>\n\n"

            "🎁 Подарунки:\n"
            "/set_prize <кількість>\n"
            "/add_prize <кількість>\n"
            "/prizes\n\n"

            "🧪 Тест:\n"
            "/set_chance 100\n"
            "/set_chance 1"
        )

    # ================= SELLER =================

    elif role == "seller":
        text = (
            "👋 Вітаю, продавець.\n\n"

            "🎟 Генерація кодів:\n"
            "/make_code\n"
            "/make_codes <кількість>\n\n"

            "📌 Як працює:\n"
            "1. Клієнт купує товар\n"
            "2. Отримує код\n"
            "3. Вводить код у бот\n"
            "4. Підписується на канал\n"
            "5. Грає\n"
            "6. Якщо виграв — отримує подарунок"
        )

    # ================= CUSTOMER =================

    else:
        text = (
            "👋 Вітаю!\n\n"

            "🎮 Камінь • Ножиці • Папір\n\n"

            "📌 Як взяти участь:\n"
            "1. Отримай код у продавця\n"
            "2. Введи код у бот\n"
            "3. Підпишись на канал\n"
            "4. Зіграй\n\n"

            "🎁 Переможці отримують подарунок.\n"
            "🏆 Один акаунт може виграти лише один раз."
        )

    await update.message.reply_text(text)