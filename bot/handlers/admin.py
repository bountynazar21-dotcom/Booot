from telegram import Update
from telegram.ext import ContextTypes

from bot.services.roles import is_admin
from bot.services.excel_export import (
    export_today_registrations,
    export_all_registrations,
)
from database.models import (
    add_prize_stock,
    create_or_update_user,
    get_all_prizes,
    get_setting,
    get_total_plays,
    get_total_wins,
    set_prize_stock,
    set_setting,
    set_user_role,
)


PRIZE_NAME = "Подарунок"


async def add_seller_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    if len(context.args) < 2:
        await message.reply_text(
            "Формат:\n/add_seller <telegram_id> <імʼя>\n\n"
            "Приклад:\n/add_seller 123456789 Іван"
        )
        return

    try:
        seller_id = int(context.args[0])
    except ValueError:
        await message.reply_text("⛔ telegram_id має бути числом.")
        return

    seller_name = " ".join(context.args[1:])

    create_or_update_user(seller_id, None, seller_name)
    set_user_role(seller_id, "seller")

    await message.reply_text(
        f"✅ Продавця додано:\n\n"
        f"👤 {seller_name}\n"
        f"🆔 {seller_id}"
    )


async def add_sellers_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    if not context.args:
        await message.reply_text("Формат:\n/add_sellers id1:імʼя,id2:імʼя")
        return

    raw = " ".join(context.args)
    items = raw.split(",")

    added = 0
    skipped = 0

    for item in items:
        try:
            seller_id, name = item.split(":", 1)
            seller_id = int(seller_id.strip())
            name = name.strip()

            if not name:
                skipped += 1
                continue

            create_or_update_user(seller_id, None, name)
            set_user_role(seller_id, "seller")
            added += 1
        except Exception:
            skipped += 1

    await message.reply_text(f"✅ Готово\n\nДодано: {added}\nПропущено: {skipped}")


async def remove_seller_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    if not context.args:
        await message.reply_text("Формат: /remove_seller <telegram_id>")
        return

    try:
        seller_id = int(context.args[0])
    except ValueError:
        await message.reply_text("⛔ telegram_id має бути числом.")
        return

    set_user_role(seller_id, "customer")
    await message.reply_text(f"✅ Видалено продавця {seller_id}")


async def stats_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    total_plays = get_total_plays()
    total_wins = get_total_wins()
    total_loses = total_plays - total_wins
    chance = get_setting("win_chance_percent", "1")
    prizes = get_all_prizes()

    prize_text = "немає"
    if prizes:
        prize_text = "\n".join([f"🎁 {row['name']}: {row['stock']} шт." for row in prizes])

    text = (
        "📊 Статистика:\n\n"
        f"🎮 Ігор: {total_plays}\n"
        f"🏆 Виграшів: {total_wins}\n"
        f"😿 Програшів: {total_loses}\n"
        f"🎯 Шанс: {chance}%\n\n"
        f"📦 Залишок подарунків:\n{prize_text}"
    )

    await message.reply_text(text)


async def set_chance_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    if not context.args:
        await message.reply_text("Формат: /set_chance 5")
        return

    try:
        chance = float(context.args[0])
    except ValueError:
        await message.reply_text("⛔ Введи число")
        return

    if chance < 0 or chance > 100:
        await message.reply_text("⛔ 0–100")
        return

    set_setting("win_chance_percent", chance)
    await message.reply_text(f"✅ Шанс: {chance}%")


async def chance_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    value = get_setting("win_chance_percent", "1")
    await message.reply_text(f"🎯 Шанс: {value}%")


async def set_prize_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    if not context.args:
        await message.reply_text("Формат: /set_prize <кількість>\nНаприклад: /set_prize 20")
        return

    try:
        stock = int(context.args[0])
    except ValueError:
        await message.reply_text("⛔ Кількість має бути числом")
        return

    if stock < 0:
        await message.reply_text("⛔ Кількість не може бути мінусовою")
        return

    set_prize_stock(PRIZE_NAME, stock)
    await message.reply_text(f"✅ Залишок подарунків встановлено: {stock} шт.")


async def add_prize_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    if not context.args:
        await message.reply_text("Формат: /add_prize <кількість>\nНаприклад: /add_prize 5")
        return

    try:
        amount = int(context.args[0])
    except ValueError:
        await message.reply_text("⛔ Кількість має бути числом")
        return

    if amount <= 0:
        await message.reply_text("⛔ Кількість має бути більше 0")
        return

    add_prize_stock(PRIZE_NAME, amount)
    await message.reply_text(f"✅ Додано подарунків: {amount} шт.")


async def prizes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    prizes = get_all_prizes()

    if not prizes:
        await message.reply_text("📦 Подарунки ще не налаштовані.\n\nВикористай /set_prize <кількість>")
        return

    text = "📦 Залишок подарунків:\n\n"
    text += "\n".join([f"🎁 {row['name']}: {row['stock']} шт." for row in prizes])

    await message.reply_text(text)


async def registrations_today_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    file_path = export_today_registrations()

    with open(file_path, "rb") as file:
        await message.reply_document(
            document=file,
            filename="registrations_today.xlsx",
            caption="📊 Реєстрації за сьогодні",
        )


async def registrations_all_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Тільки для адміна")
        return

    file_path = export_all_registrations()

    with open(file_path, "rb") as file:
        await message.reply_document(
            document=file,
            filename="registrations_all.xlsx",
            caption="📊 Реєстрації за весь час",
        )