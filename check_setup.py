"""Проверка настроек QAZER HOTEL.

Запуск из папки lab2:
    python check_setup.py            (Windows: .\\.venv\\Scripts\\python.exe check_setup.py)

Скрипт ничего не меняет: только проверяет .env, подключение к PostgreSQL,
таблицы и права, и пишет, что исправить.
"""

import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OK, BAD = "  [OK] ", "  [!!] "
problems = 0


def bad(text):
    global problems
    problems += 1
    print(BAD + text)


print("QAZER HOTEL — проверка настроек\n")

# 1. Python и библиотеки
print("1. Python и библиотеки")
print(OK + "Python " + sys.version.split()[0] + " → " + sys.executable)
missing = []
for module in ("flask", "psycopg", "dotenv", "PIL", "tzdata"):
    try:
        __import__(module)
    except ImportError:
        missing.append(module)
if missing:
    bad(
        "Не установлены: "
        + ", ".join(missing)
        + ". Выполните: python -m pip install -r requirements.txt "
        "(тем же python, которым запускаете Flask)."
    )
    sys.exit(1)
print(OK + "Все библиотеки из requirements.txt установлены")

# 2. Файл .env
print("\n2. Файл .env")
env = BASE / ".env"
if not env.exists():
    txt = BASE / ".env.txt"
    if txt.exists():
        bad("Найден .env.txt — переименуйте его в .env (без .txt).")
    else:
        bad("Нет файла .env рядом с app.py. Скопируйте .env.example в .env.")
    sys.exit(1)
raw = env.read_bytes()
if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
    bad(
        ".env сохранён в UTF-16. Откройте его в IDEA/Блокноте и сохраните как UTF-8."
    )
    sys.exit(1)
from dotenv import load_dotenv

load_dotenv(env, encoding="utf-8-sig")
for key in ("PGDATABASE", "PGHOST", "PGPORT", "PGUSER", "PGPASSWORD", "SECRET_KEY"):
    value = os.getenv(key, "").strip()
    if not value:
        bad(key + " пустой. Заполните его в .env.")
    elif key in ("PGPASSWORD", "SECRET_KEY"):
        print(OK + key + " задан (" + str(len(value)) + " симв.)")
    else:
        print(OK + key + " = " + value)
if os.getenv("PGUSER", "").strip() == "postgres":
    print(
        "  [i]  PGUSER=postgres работает, но по инструкции нужен qazer_app "
        "(владелец таблиц)."
    )

# 3. Подключение к PostgreSQL
print("\n3. Подключение к PostgreSQL")
import psycopg

try:
    db = psycopg.connect(connect_timeout=5)
except UnicodeDecodeError:
    bad(
        "Сервер вернул ошибку в кодировке Windows. Чаще всего это неверный пароль "
        "PGPASSWORD или неверный PGUSER."
    )
    sys.exit(1)
except psycopg.OperationalError as exc:
    text = str(exc)
    if "password authentication failed" in text or "пароль" in text.lower():
        bad("Неверный пароль для " + os.getenv("PGUSER", "") + ". Проверьте PGPASSWORD.")
    elif "does not exist" in text or "не существует" in text:
        bad("База или роль не существует: " + text.strip().splitlines()[-1])
    elif "Connection refused" in text or "timeout" in text.lower():
        bad(
            "PostgreSQL не отвечает на "
            + os.getenv("PGHOST", "localhost")
            + ":"
            + os.getenv("PGPORT", "5432")
            + ". Запустите службу postgresql в services.msc и проверьте порт."
        )
    else:
        bad("Ошибка подключения: " + text.strip())
    sys.exit(1)
print(OK + "Подключено: " + db.execute("SELECT current_database()||' как '||current_user").fetchone()[0])

# 4. Таблицы и права
print("\n4. Таблицы")
tables = ("users", "rooms", "bookings", "services", "booking_services")
for table in tables:
    try:
        n = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        print(OK + f"{table}: {n} строк")
    except psycopg.errors.UndefinedTable:
        db.rollback()
        bad(
            f"Нет таблицы {table}. В Query Tool базы {os.getenv('PGDATABASE')} "
            "выполните database/schema.sql, затем database/seed.sql."
        )
    except psycopg.errors.InsufficientPrivilege:
        db.rollback()
        bad(
            f"Нет прав на {table}: таблицы созданы другим пользователем. "
            f"От имени postgres выполните: ALTER TABLE {table} OWNER TO "
            f"{os.getenv('PGUSER')};"
        )
rooms = 0
try:
    rooms = db.execute("SELECT count(*) FROM rooms").fetchone()[0]
except psycopg.Error:
    db.rollback()
if rooms == 0 and not problems:
    bad("Таблица rooms пустая. Выполните database/seed.sql (один раз).")
admins = 0
try:
    admins = db.execute("SELECT count(*) FROM users WHERE role='admin'").fetchone()[0]
except psycopg.Error:
    db.rollback()
if not admins:
    print(
        "  [i]  Администратора пока нет. Зарегистрируйтесь на сайте и выдайте роль "
        "admin (README, раздел First administrator)."
    )
db.close()

print()
if problems:
    print(f"Найдено проблем: {problems}. Исправьте их и запустите проверку снова.")
    sys.exit(1)
print("Всё готово. Запуск сайта: python -m flask --app app run → http://127.0.0.1:5000")
