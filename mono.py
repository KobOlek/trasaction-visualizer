import time

import requests

from config import API_KEY, JAR_ID, WEBHOOK_BASE_URL

API_URL = "https://api.monobank.ua"
HEADERS = {"X-Token": API_KEY}
TIMEOUT = 10


def activate_webhook(secret: str) -> bool:
    payload = {"webHookUrl": f"{WEBHOOK_BASE_URL}/mono-webhook/{secret}"}

    try:
        response = requests.post(f"{API_URL}/personal/webhook", headers=HEADERS, json=payload, timeout=TIMEOUT)
    except requests.RequestException as e:
        print(f"❌ Помилка активації: {type(e).__name__}")
        return False

    if response.status_code != 200:
        print(f"❌ Помилка активації: {response.status_code}")
        return False

    print("✅ Вебхук успішно активовано в Monobank!")
    return True


def get_jar_history(jar_id: str = JAR_ID) -> list:
    """Операції банки за останні 31 день. Суми в копійках."""
    time_to = int(time.time())
    time_from = time_to - 31 * 24 * 60 * 60

    response = requests.get(f"{API_URL}/personal/statement/{jar_id}/{time_from}/{time_to}",
                            headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()
