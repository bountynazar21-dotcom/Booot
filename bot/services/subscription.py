from telegram.error import TelegramError


async def is_user_subscribed(bot, channel_username: str, user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=f"@{channel_username}", user_id=user_id)
        return member.status in ("member", "administrator", "creator")
    except TelegramError:
        return False