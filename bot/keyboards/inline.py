from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def subscribe_keyboard(channel_username: str):
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="📢 Підписатися на канал",
                    url=f"https://t.me/{channel_username}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Я підписався",
                    callback_data="check_subscription",
                )
            ],
        ]
    )


def game_keyboard():
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🪨 Камінь", callback_data="play:rock"),
                InlineKeyboardButton("✂️ Ножиці", callback_data="play:scissors"),
                InlineKeyboardButton("📄 Папір", callback_data="play:paper"),
            ]
        ]
    )