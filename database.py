from datetime import datetime, timedelta

import psycopg

from config import DB_URL, TIMEZONE


def init_db():
    with psycopg.connect(DB_URL) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS transactions
            (
                id SERIAL PRIMARY KEY,
                description TEXT,
                amount NUMERIC,
                timestamp TIMESTAMP,
                balance NUMERIC
            )
        ''')
        conn.execute('ALTER TABLE transactions ADD COLUMN IF NOT EXISTS tx_id TEXT')
        conn.execute('CREATE UNIQUE INDEX IF NOT EXISTS transactions_tx_id_key ON transactions (tx_id)')


def to_kyiv_time(unix_time: int) -> datetime:
    return datetime.fromtimestamp(unix_time, tz=TIMEZONE).replace(tzinfo=None)


def save_transaction(conn, item: dict) -> bool:
    """Зберігає операцію Monobank. Повертає True, якщо додано новий запис."""
    tx_id = item["id"]
    description = item.get("description", "Поповнення банки")
    amount = item["amount"] / 100
    balance = item.get("balance", 0) / 100
    time = to_kyiv_time(item["time"])

    if conn.execute('SELECT 1 FROM transactions WHERE tx_id = %s', (tx_id,)).fetchone():
        return False

    # Записи, збережені до появи tx_id: прив'язуємо ID і виправляємо час,
    # щоб не створити дубль. Старий час міг відрізнятися на кілька годин.
    claimed = conn.execute('''
        UPDATE transactions SET tx_id = %s, timestamp = %s
        WHERE id = (
            SELECT id FROM transactions
            WHERE tx_id IS NULL AND description = %s AND amount = %s AND balance = %s
              AND timestamp BETWEEN %s AND %s
            ORDER BY id LIMIT 1
        )
    ''', (tx_id, time, description, amount, balance,
          time - timedelta(hours=4), time + timedelta(hours=4)))
    if claimed.rowcount:
        return False

    inserted = conn.execute('''
        INSERT INTO transactions (tx_id, description, amount, timestamp, balance)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (tx_id) DO NOTHING
    ''', (tx_id, description, amount, time, balance))
    return inserted.rowcount == 1
