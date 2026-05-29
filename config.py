import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME")
DB_PATH = os.getenv("DB_PATH", "data/shop_game.db")

ADMIN_IDS = [
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
]

MAX_WINNERS = int(os.getenv("MAX_WINNERS", "200"))
MAX_PLAYS = int(os.getenv("MAX_PLAYS", "30000"))