import os
from pathlib import Path

from dotenv import load_dotenv


BOT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BOT_DIR.parent
load_dotenv(PROJECT_DIR / ".env")


BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN не задан. Создайте .env по образцу .env.example.")

DB_PATH = Path(os.getenv("DB_PATH", str(BOT_DIR / "wishes.db")))
if not DB_PATH.is_absolute():
    DB_PATH = PROJECT_DIR / DB_PATH
