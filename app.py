from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN
from database.db import init_db
from database.models import create_tables

from bot.handlers import (
    add_seller_handler,
    add_sellers_handler,
    remove_seller_handler,

    stats_handler,

    set_chance_handler,
    chance_handler,

    set_prize_handler,
    add_prize_handler,
    prizes_handler,

    registrations_today_handler,
    registrations_all_handler,

    check_subscription_handler,
    customer_code_handler,

    make_code_handler,
    make_codes_handler,

    play_handler,
    start_handler,
)


def main():
    init_db()
    create_tables()

    app = Application.builder().token(BOT_TOKEN).build()

    # ===== START =====
    app.add_handler(CommandHandler("start", start_handler))

    # ===== ADMIN =====
    app.add_handler(CommandHandler("add_seller", add_seller_handler))
    app.add_handler(CommandHandler("add_sellers", add_sellers_handler))
    app.add_handler(CommandHandler("remove_seller", remove_seller_handler))

    app.add_handler(CommandHandler("stats", stats_handler))

    app.add_handler(CommandHandler("set_chance", set_chance_handler))
    app.add_handler(CommandHandler("chance", chance_handler))

    # ===== GIFTS / PRIZES =====
    app.add_handler(CommandHandler("set_prize", set_prize_handler))
    app.add_handler(CommandHandler("add_prize", add_prize_handler))
    app.add_handler(CommandHandler("prizes", prizes_handler))

    # ===== EXCEL REPORTS =====
    app.add_handler(CommandHandler("registrations_today", registrations_today_handler))
    app.add_handler(CommandHandler("registrations_all", registrations_all_handler))

    # ===== SELLER =====
    app.add_handler(CommandHandler("make_code", make_code_handler))
    app.add_handler(CommandHandler("make_codes", make_codes_handler))

    # ===== CALLBACKS =====
    app.add_handler(
        CallbackQueryHandler(
            check_subscription_handler,
            pattern="^check_subscription$",
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            play_handler,
            pattern="^play:(rock|paper|scissors)$",
        )
    )

    # ===== CUSTOMER TEXT CODE =====
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            customer_code_handler,
        )
    )

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()