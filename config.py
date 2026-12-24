from dotenv import load_dotenv
from os import getenv, path

# loading .env
load_dotenv()
BOT_TOKEN = getenv("BOT_TOKEN")
API_ID = getenv("TG_API_ID")
API_HASH = getenv("TG_API_HASH")
OWNER_ID = int(getenv("TG_OWNER_ID"))
BOT_NAME = getenv("BOT_NAME")
LOGLEVEL = getenv("LOGLEVEL").upper()
STATE_DIR = getenv("STATE_DIR")

DB_PATH = path.join(STATE_DIR, "relay-telegram-bot.sqlite3")
