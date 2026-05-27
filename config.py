import os
from dotenv import load_dotenv

load_dotenv()

WB_API_KEY = os.getenv("WB_API_KEY", "")
DB_PATH = os.getenv("DB_PATH", "data/wb_analytics.db")
DAYS_IDLE_THRESHOLD = int(os.getenv("DAYS_IDLE_THRESHOLD", "30"))

WB_BASE_URL = "https://suppliers-api.wildberries.ru"
HEADERS = {"Authorization": WB_API_KEY}
