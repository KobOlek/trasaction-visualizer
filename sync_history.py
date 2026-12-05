import psycopg

from config import DB_URL
from database import init_db, save_transaction
from mono import get_jar_history


def sync_history():
    init_db()
    history = get_jar_history()

    if not history:
        print("History is empty.")
        return

    print(f"{len(history)} transactions received. Saving to database...")

    with psycopg.connect(DB_URL) as conn:
        added = sum(save_transaction(conn, tx) for tx in reversed(history))

    print(f"{added} new transactions saved.")


if __name__ == "__main__":
    sync_history()
