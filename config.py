import os
from dotenv import load_dotenv

load_dotenv()

# Конфігурація бота
BOT_TOKEN = os.getenv('BOT_TOKEN')
CHANNEL_ID = os.getenv('CHANNEL_ID')
ADMIN_ID = os.getenv('ADMIN_ID')  # Ваш Telegram ID

# Налаштування бази даних
DATABASE_PATH = 'bot_database.db'

# Налаштування розсилки
DEFAULT_SCHEDULE_TIME = "09:00"  # Час за замовчуванням для розсилки 