import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Не задано змінну середовища {name}")
    return value


def require_secret(name: str) -> str:
    value = require(name)
    if len(value) < 24:
        raise RuntimeError(f"{name} має містити щонайменше 24 символи")
    return value


DB_URL = require("DATABASE_URL")
API_KEY = require("API_KEY")

JAR_ID = os.getenv("JAR_ID", "nwxAv5X9hnzaHWK6y7P86axFL9FG91g")
JAR_TITLE = os.getenv("JAR_TITLE", "Общак Центурії")
WEBHOOK_BASE_URL = os.getenv("WEBHOOK_BASE_URL", "https://trasaction-visualizer.onrender.com").rstrip("/")

TIMEZONE = ZoneInfo("Europe/Kyiv")
