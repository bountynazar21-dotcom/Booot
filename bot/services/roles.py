from config import ADMIN_IDS
from database.models import get_user


def is_admin(telegram_id: int) -> bool:
    return telegram_id in ADMIN_IDS


def is_seller(telegram_id: int) -> bool:
    user = get_user(telegram_id)
    if not user:
        return False
    keys = user.keys()
    if "role" not in keys:
        return False
    return user["role"] == "seller"


def is_customer(telegram_id: int) -> bool:
    user = get_user(telegram_id)
    if not user:
        return True
    keys = user.keys()
    if "role" not in keys:
        return True
    return user["role"] == "customer"


def get_role(telegram_id: int) -> str:
    if is_admin(telegram_id):
        return "admin"

    user = get_user(telegram_id)
    if not user:
        return "customer"

    keys = user.keys()
    if "role" not in keys:
        return "customer"

    return user["role"] or "customer"