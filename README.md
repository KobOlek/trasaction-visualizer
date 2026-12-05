# Transaction Visualizer

Вебсторінка, яка показує баланс і виписку банки Monobank. Нові операції надходять через вебхук і зберігаються в PostgreSQL.

> **In short:** a Flask app that receives Monobank webhooks, stores jar transactions in PostgreSQL and shows the balance and history on a web page.

## Можливості

- Приймає операції від Monobank через вебхук і відбирає лише потрібну банку.
- Зберігає опис, суму, час і залишок у PostgreSQL.
- Показує поточний баланс і список операцій, нові зверху.
- Виділяє надходження зеленим, а витрати червоним.
- Приховує на сторінці операції менші за 1 ₴.
- Імпортує історію банки за останні 31 день без повторного додавання операцій.
- Приймає вебхук лише за секретною адресою.
- Показує час за Києвом.

## Технології

Python, Flask, PostgreSQL (psycopg 3), Monobank API, Gunicorn.

## Як це працює

```
Monobank ──POST /mono-webhook/<секрет>──> Flask ──> PostgreSQL ──> сторінка "/"
```

| Файл | Призначення |
|---|---|
| `app.py` | Вебзастосунок і маршрути |
| `mono.py` | Запити до Monobank API |
| `database.py` | Таблиця та збереження операцій |
| `config.py` | Налаштування з `.env` |
| `sync_history.py` | Імпорт історії операцій |
| `templates/index.html` | Сторінка з балансом і випискою |

| Маршрут | Метод | Дія |
|---|---|---|
| `/` | GET | Баланс і список операцій |
| `/mono-webhook/<WEBHOOK_SECRET>` | GET, POST | Перевірка адреси та приймання операцій |
| `/activate/<ADMIN_SECRET>` | GET | Реєстрація вебхука |

## Запуск

### 1. Підготовка

Потрібні Python 3, база PostgreSQL і персональний токен Monobank API.

```bash
git clone https://github.com/KobOlek/trasaction-visualizer.git
cd trasaction-visualizer
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Налаштування

Створіть файл `.env` у корені проєкту. Не додавайте його в Git.

```env
DATABASE_URL=postgresql://user:password@localhost:5432/transactions
API_KEY=your_monobank_token
WEBHOOK_SECRET=long_random_string
ADMIN_SECRET=another_long_random_string
JAR_ID=your_jar_id
JAR_TITLE=Моя банка
WEBHOOK_BASE_URL=https://your-app.example.com
```

Секрети мають містити щонайменше 24 символи. Згенерувати:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

`JAR_ID`, `JAR_TITLE` і `WEBHOOK_BASE_URL` мають значення за замовчуванням у `config.py`.

### 3. Старт

Локально:

```bash
python app.py
```

Сторінка буде доступна за адресою `http://localhost:5000`. Таблиця в базі створюється автоматично.

На сервері:

```bash
gunicorn app:app
```

### 4. Реєстрація вебхука

Після розгортання відкрийте один раз:

```
https://your-app.example.com/activate/<ADMIN_SECRET>
```

### 5. Імпорт історії

Можна запускати повторно:

```bash
python sync_history.py
```

## Плани

- [ ] Посторінковий вивід операцій
- [ ] Автоматичні тести в репозиторії


