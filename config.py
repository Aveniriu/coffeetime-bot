import os
from pathlib import Path
from dotenv import load_dotenv

# Находим папку проекта
current_dir = Path(__file__).parent
env_path = current_dir / '.env'

print(f"🔍 Загружаем .env из: {env_path}")

# Загружаем .env из папки проекта
if load_dotenv(env_path):
    print("✅ .env успешно загружен!")
else:
    print(f"❌ Не удалось загрузить .env из {env_path}")

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
    CAFE_NAME = os.getenv("CAFE_NAME", "CoffeeTime ☕")
    OPEN_TIME = os.getenv("OPEN_TIME", "08:00")
    CLOSE_TIME = os.getenv("CLOSE_TIME", "23:00")
    TABLES_COUNT = int(os.getenv("TABLES_COUNT", "10"))
    DATABASE_URL = "sqlite:///bookings.db"

config = Config()
