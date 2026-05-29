from telegram import Update
from telegram.ext import ContextTypes

from bot.services.roles import is_admin
from database.models import (
    create_prize_barcode,
    get_unused_barcodes,
    get_used_barcodes,
)


async def add_barcode_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    if not context.args:
        await message.reply_text("Формат: /add_barcode <штрихкод>")
        return

    barcode = context.args[0].strip()

    try:
        create_prize_barcode(barcode)
    except Exception:
        await message.reply_text("⚠️ Такий штрихкод вже існує або сталася помилка.")
        return

    await message.reply_text(f"✅ Штрихкод додано:\n`{barcode}`", parse_mode="Markdown")


async def add_barcodes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    raw_text = " ".join(context.args).strip()

    if not raw_text:
        await message.reply_text(
            "Формат:\n"
            "/add_barcodes 111,222,333\n\n"
            "Або кожен з нового рядка після команди."
        )
        return

    items = []
    for part in raw_text.replace("\n", ",").split(","):
        code = part.strip()
        if code:
            items.append(code)

    added = 0
    skipped = 0

    for barcode in items:
        try:
            create_prize_barcode(barcode)
            added += 1
        except Exception:
            skipped += 1

    await message.reply_text(
        "✅ Завантаження завершено\n\n"
        f"Додано: {added}\n"
        f"Пропущено: {skipped}"
    )


async def barcodes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    if not user or not message:
        return

    if not is_admin(user.id):
        await message.reply_text("⛔ Команда тільки для адміна.")
        return

    unused = get_unused_barcodes()
    used = get_used_barcodes()

    unused_text = "\n".join([f"• {row['barcode']}" for row in unused[:30]])

    if not unused_text:
        unused_text = "немає"

    text = (
        "🎟 Штрихкоди\n\n"
        f"Доступно: {len(unused)}\n"
        f"Використано: {len(used)}\n\n"
        f"Доступні коди:\n{unused_text}"
    )

    if len(unused) > 30:
        text += f"\n\n...і ще {len(unused) - 30}"

    await message.reply_text(text)