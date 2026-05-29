import random

from database.models import get_setting

CHOICES = {
    "rock": "🪨 Камінь",
    "scissors": "✂️ Ножиці",
    "paper": "📄 Папір",
}

LOSE_AGAINST = {
    "rock": "paper",
    "paper": "scissors",
    "scissors": "rock",
}

WIN_AGAINST = {
    "rock": "scissors",
    "paper": "rock",
    "scissors": "paper",
}


def get_win_chance_percent() -> float:
    value = get_setting("win_chance_percent", "1")
    try:
        chance = float(value)
    except ValueError:
        chance = 1.0

    if chance < 0:
        chance = 0

    if chance > 100:
        chance = 100

    return chance


def should_win() -> bool:
    chance = get_win_chance_percent()
    return random.random() < chance / 100


def build_round(user_choice: str):
    win = should_win()

    if win:
        result = "win"
        bot_choice = WIN_AGAINST[user_choice]
    else:
        result = "lose"
        bot_choice = LOSE_AGAINST[user_choice]

    return {
        "user_choice": user_choice,
        "user_choice_label": CHOICES[user_choice],
        "bot_choice": bot_choice,
        "bot_choice_label": CHOICES[bot_choice],
        "result": result,
    }


def get_result_text(result: str) -> str:
    texts = {
        "win": "🎉 Ти виграв. Покажи цей екран продавцю.",
        "lose": "🙂 Цього разу без виграшу. Покажи цей екран продавцю.",
    }
    return texts[result]