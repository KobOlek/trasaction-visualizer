import hmac

import psycopg
from flask import Flask, request, jsonify, render_template, redirect, abort
from psycopg.rows import dict_row

from config import DB_URL, JAR_ID, JAR_TITLE, require_secret
from database import init_db, save_transaction
from mono import activate_webhook

WEBHOOK_SECRET = require_secret("WEBHOOK_SECRET")
ADMIN_SECRET = require_secret("ADMIN_SECRET")

app = Flask(__name__)

init_db()


def check_secret(given: str, expected: str):
    # 404, щоб не підказувати, що маршрут існує
    if not hmac.compare_digest(given.encode(), expected.encode()):
        abort(404)


@app.route("/")
def show_statement():
    with psycopg.connect(DB_URL) as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute('SELECT description, amount, timestamp, balance FROM transactions '
                           'ORDER BY timestamp DESC, id DESC')
            rows = cursor.fetchall()

    current_balance = float(rows[0]["balance"] or 0) if rows else 0.0

    transactions = [
        {
            "description": row["description"],
            "amount": float(row["amount"] or 0),
            "time": row["timestamp"].strftime("%d.%m.%Y %H:%M"),
            "balance": float(row["balance"] or 0),
        }
        for row in rows
        if abs(row["amount"] or 0) >= 1
    ]

    return render_template(
        "index.html",
        jar_name=JAR_TITLE,
        balance=round(current_balance, 2),
        transactions=transactions
    )


# GET потрібен: Monobank перевіряє ним адресу під час реєстрації вебхука
@app.route("/mono-webhook/<secret>", methods=["GET", "POST"])
def mono_webhook(secret):
    check_secret(secret, WEBHOOK_SECRET)

    if request.method == "GET":
        return jsonify({"status": "ok"}), 200

    req_data = request.get_json(silent=True)
    if not isinstance(req_data, dict):
        return jsonify({"status": "error"}), 400

    if req_data.get("type") != "StatementItem":
        return jsonify({"status": "ignored"}), 200

    data = req_data.get("data")
    if not isinstance(data, dict):
        return jsonify({"status": "error"}), 400

    if data.get("account") != JAR_ID:
        return jsonify({"status": "ignored"}), 200

    item = data.get("statementItem")
    if not (isinstance(item, dict)
            and isinstance(item.get("id"), str) and item["id"]
            and isinstance(item.get("amount"), int)
            and isinstance(item.get("time"), int)):
        return jsonify({"status": "error"}), 400

    with psycopg.connect(DB_URL) as conn:
        added = save_transaction(conn, item)

    return jsonify({"status": "success" if added else "duplicate"}), 200


@app.route("/activate/<secret>")
def setup_webhook(secret):
    check_secret(secret, ADMIN_SECRET)
    if not activate_webhook(WEBHOOK_SECRET):
        return jsonify({"status": "error"}), 502
    return redirect("/")


if __name__ == "__main__":
    app.run(port=5000)
