import os
import sys
from datetime import date
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from flask import (
    Flask,
    Response,
    abort,
    g,
    jsonify,
    redirect,
    request,
    send_from_directory,
    session,
)
from psycopg.rows import dict_row
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

from validation import Problem, account, dates, integer, inventory, money

BASE = Path(__file__).resolve().parent
# utf-8-sig: .env files saved by Windows Notepad/PowerShell may start with a BOM.
load_dotenv(BASE / ".env", encoding="utf-8-sig")
if not os.getenv("SECRET_KEY", "").strip():
    sys.exit(
        "\n[QAZER] SECRET_KEY не задан. Создайте файл .env рядом с app.py "
        "(скопируйте .env.example) и заполните SECRET_KEY, PGUSER, PGPASSWORD.\n"
        "Проверка настроек: python check_setup.py\n"
    )
app = Flask(__name__)
app.json.ensure_ascii = False  # readable Kazakh text when /api/... is opened in a browser
app.config.update(
    SECRET_KEY=os.environ["SECRET_KEY"].strip(),
    MAX_CONTENT_LENGTH=3 * 1024**2,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1",
)

KEYS = {
    "users": "user_id",
    "rooms": "room_id",
    "services": "service_id",
    "bookings": "booking_id",
    "booking_services": "booking_id,service_id",
}
USER_COLUMNS = "user_id,username,email,birth_year,role,created_at"
PAGES = set(
    [
        "index",
        "rooms",
        "services",
        "about",
        "contact",
        "checkout",
        "account",
        "registration",
        "interactive",
        "javascript",
        "posts",
        "users",
        "practice-registration",
        "admin",
    ]
)


def connect():
    try:
        return psycopg.connect(
            row_factory=dict_row,
            connect_timeout=5,
            options=os.getenv("PGOPTIONS", "") + " -c timezone=Asia/Almaty",
        )
    except Exception as exc:  # Windows may also raise UnicodeDecodeError here
        app.logger.error(
            "Нет подключения к PostgreSQL (%s@%s:%s/%s): %s. "
            "Проверьте службу PostgreSQL и PGUSER/PGPASSWORD в .env. "
            "Подробнее: python check_setup.py",
            os.getenv("PGUSER") or "?",
            os.getenv("PGHOST") or "localhost",
            os.getenv("PGPORT") or "5432",
            os.getenv("PGDATABASE") or "?",
            str(exc).strip() or type(exc).__name__,
        )
        raise Problem("Дерекқорға қосылу мүмкін емес. .env баптауларын тексеріңіз.", 503)


def query(sql, args=()):
    if "db" not in g:
        g.db = connect()
    return g.db.execute(sql, args)


@app.after_request
def finish(response):
    if "db" in g and response.status_code < 400:
        g.db.commit()
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    if request.path.startswith("/api/") or request.path == "/admin.html":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.teardown_appcontext
def close(error):
    if "db" in g:
        g.db.close()


@app.errorhandler(Exception)
def error(exc):
    if isinstance(exc, HTTPException):
        if not request.path.startswith("/api/"):
            return exc
        exc = Problem(exc.description, exc.code)
    elif isinstance(exc, psycopg.errors.UndefinedTable):
        app.logger.error("Таблицы не найдены: выполните database/schema.sql и seed.sql в базе %s", os.getenv("PGDATABASE"))
        exc = Problem("Дерекқор кестелері жоқ. schema.sql және seed.sql орындаңыз.", 503)
    elif isinstance(exc, psycopg.errors.InsufficientPrivilege):
        app.logger.error("Нет прав на таблицы: таблицы созданы не от имени %s. См. WINDOWS-RU.md, раздел 7", os.getenv("PGUSER"))
        exc = Problem("Кестелерге қол жеткізу құқығы жоқ (PGUSER).", 503)
    elif isinstance(exc, psycopg.errors.ExclusionViolation):
        exc = Problem("Бұл күндері нөмір бос емес.", 409)
    elif isinstance(exc, psycopg.errors.UniqueViolation):
        key = exc.diag.constraint_name or ""
        field = (
            "email"
            if "email" in key
            else "username"
            if key.startswith("users_")
            else None
        )
        exc = Problem(
            "Жазба бұрыннан бар.", 409, {field: "Бұрыннан бар."} if field else {}
        )
    elif isinstance(
        exc, (psycopg.errors.ForeignKeyViolation, psycopg.errors.RestrictViolation)
    ):
        exc = Problem(
            "Байланысты жазбаларды тексеріңіз. ID жоқ немесе қолданыста.", 409
        )
    elif isinstance(exc, (psycopg.IntegrityError, psycopg.DataError)):
        exc = Problem("Өріс мәнін немесе ұзындығын тексеріңіз.")
    elif isinstance(exc, psycopg.OperationalError):
        exc = Problem("Дерекқор қолжетімсіз.", 503)
    elif not isinstance(exc, Problem):
        app.logger.exception("Unexpected request failure")
        exc = Problem("Сервер қатесі.", 500)
    return jsonify(error=exc.message, fields=exc.fields), exc.status


@app.before_request
def guard():
    # Browsers cannot submit this custom header cross-origin without CORS approval.
    if (
        request.method not in ("GET", "HEAD", "OPTIONS")
        and request.headers.get("X-Qazer") != "1"
    ):
        raise Problem("Сұрау қабылданбады.", 403)
    g.user = None
    if session.get("uid") and (
        request.path.startswith("/api/") or request.path == "/admin.html"
    ):
        g.user = query(
            f"SELECT {USER_COLUMNS} FROM users WHERE user_id=%s", (session["uid"],)
        ).fetchone()
    if request.path == "/admin.html" and (not g.user or g.user["role"] != "admin"):
        # A page request gets a normal redirect, not a raw JSON error.
        return redirect("account.html?admin=1")
    admin = request.path.startswith("/api/admin/")
    if (admin or request.path in ("/api/bookings", "/api/photo")) and not g.user:
        raise Problem("Алдымен жүйеге кіріңіз.", 401)
    if admin and g.user["role"] != "admin":
        raise Problem("Кіруге рұқсат жоқ.", 403)


@app.get("/favicon.ico")
def favicon():
    return send_from_directory(BASE / "static", "favicon.svg", mimetype="image/svg+xml")


@app.get("/api/health")
def health():
    """Quick self-check for the defence: is the database reachable and seeded?"""
    counts = {
        t: query(f"SELECT count(*) AS n FROM {t}").fetchone()["n"] for t in KEYS
    }
    return jsonify(ok=True, database=os.getenv("PGDATABASE"), tables=counts)


@app.route("/")
@app.route("/<name>")
def page(name="index.html"):
    if name not in {p + ".html" for p in PAGES} | {
        "style.css",
        "task5.js",
        "script.js",
        "wireframe.svg",
    }:
        abort(404)
    return send_from_directory(BASE, name)


def body():
    data = request.get_json()
    if not isinstance(data, dict):
        raise Problem("JSON object required")
    return data


def rows(cursor):
    return jsonify(
        [
            {k: v.isoformat() if isinstance(v, date) else v for k, v in r.items()}
            for r in cursor
        ]
    )


@app.get("/api/session")
def current():
    return jsonify(g.user)


@app.post("/api/register")
def register():
    values = account(request.form, True, request.files.get("photo"))
    user = save("users", values)
    session.clear()
    session["uid"] = user["user_id"]
    return jsonify(user), 201


@app.get("/api/photo")
def portrait():
    data = query(
        "SELECT photo FROM users WHERE user_id=%s", (g.user["user_id"],)
    ).fetchone()
    return (
        Response(data["photo"], mimetype="image/jpeg") if data["photo"] else ("", 204)
    )


@app.post("/api/login")
def login():
    data = body()
    user = query(
        "SELECT user_id,password_hash FROM users WHERE lower(email)=lower(%s)",
        (str(data.get("email", "")).strip(),),
    ).fetchone()
    if not user or not check_password_hash(
        user["password_hash"], str(data.get("password", ""))
    ):
        raise Problem("Email немесе құпиясөз дұрыс емес.", 401)
    session.clear()
    session["uid"] = user["user_id"]
    return jsonify(ok=True)


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/rooms")
def rooms():
    args = request.args
    sql = "SELECT * FROM rooms WHERE status='available' AND capacity >= %s"
    params = [integer(args.get("guests") or 1, 100)]
    if args.get("room_type"):
        sql += " AND room_type ILIKE %s"
        params.append("%" + args["room_type"] + "%")
    if args.get("price"):
        sql += " AND price_per_night <= %s"
        params.append(money(args["price"], True))
    if args.get("room_id"):
        sql += " AND room_id=%s"
        params.append(integer(args["room_id"]))
    if args.get("check_in") or args.get("check_out"):
        start, end = dates(args)
        sql += """ AND NOT EXISTS (SELECT FROM bookings b WHERE b.room_id=rooms.room_id
            AND b.status <> 'cancelled' AND b.check_in < %s AND b.check_out > %s)"""
        params.extend([end, start])
    return rows(query(sql + " ORDER BY price_per_night, room_id", params))


@app.get("/api/services")
def services():
    return rows(query("SELECT * FROM services WHERE available ORDER BY service_id"))


def booking(data, uid, previous=None):
    start, end = dates(data, previous["check_in"] if previous else None)
    guests = integer(data.get("guests"), 100)
    status = data.get("status", "confirmed")
    if status not in ("pending", "confirmed", "cancelled"):
        raise Problem("Мәртебе дұрыс емес.")
    room = query(
        "SELECT * FROM rooms WHERE room_id=%s FOR UPDATE",
        (integer(data.get("room_id")),),
    ).fetchone()
    if not room or (room["status"] != "available" and status != "cancelled"):
        raise Problem("Нөмір қолжетімсіз.", 409)
    if guests > room["capacity"]:
        raise Problem("Қонақ саны нөмір сыйымдылығынан асады.")
    total = (end - start).days * room["price_per_night"]
    if previous and (room["room_id"], start, end) == (
        previous["room_id"],
        previous["check_in"],
        previous["check_out"],
    ):
        total = previous["total_price"]
    return dict(
        user_id=uid,
        room_id=room["room_id"],
        check_in=start,
        check_out=end,
        guests=guests,
        status=status,
        total_price=total,
    )


@app.route("/api/bookings", methods=["GET", "POST"])
def bookings():
    uid = g.user["user_id"]
    if request.method in ("GET", "HEAD"):
        return rows(
            query(
                """SELECT b.*,r.room_type,r.room_number FROM bookings b JOIN rooms r USING(room_id)
            WHERE b.user_id=%s ORDER BY booking_id DESC""",
                (uid,),
            )
        )
    data = body()
    data["status"] = "confirmed"
    return jsonify(save("bookings", booking(data, uid))), 201


# Identifiers come only from KEYS and the server-side validation functions.
def save(table, values, where="", ids=()):
    columns = ",".join(values)
    placeholders = ",".join(["%s"] * len(values))
    if where:
        statement = f"UPDATE {table} SET ({columns})=ROW({placeholders}) WHERE {where}"
    else:
        statement = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
    returning = KEYS[table] + (",total_price" if table == "bookings" else "")
    result = query(
        statement + " RETURNING " + returning, (*values.values(), *ids)
    ).fetchone()
    if not result:
        abort(404)
    return result


@app.route("/api/admin/<table>", methods=["GET", "POST"])
@app.route("/api/admin/<table>/<key>", methods=["PUT", "DELETE"])
def admin(table, key=None):
    if table not in KEYS:
        abort(404)
    if request.method in ("GET", "HEAD"):
        columns = USER_COLUMNS if table == "users" else "*"
        return rows(query(f"SELECT {columns} FROM {table} ORDER BY {KEYS[table]}"))
    ids = []
    where = ""
    if key:
        ids = [integer(i) for i in key.split(",")]
        keys = KEYS[table].split(",")
        if len(ids) != len(keys):
            abort(400)
        where = " AND ".join(k + "=%s" for k in keys)
        if table == "users" and ids[0] == g.user["user_id"]:
            raise Problem("Өз әкімші тіркелгіңізді өзгертуге болмайды.", 403)
        if request.method == "DELETE":
            if not query(f"DELETE FROM {table} WHERE {where}", ids).rowcount:
                abort(404)
            return jsonify(ok=True)
    data = body()
    if table == "users":
        values = account(data, editing=bool(key))
    elif table == "bookings":
        previous = None
        if key:
            previous = query(
                "SELECT * FROM bookings WHERE booking_id=%s FOR UPDATE", ids
            ).fetchone()
            if not previous:
                abort(404)
        values = booking(data, integer(data.get("user_id")), previous)
    elif table == "booking_services":
        values = dict(
            booking_id=integer(data.get("booking_id")),
            service_id=integer(data.get("service_id")),
            quantity=integer(data.get("quantity"), 1000),
        )
    else:
        values = inventory(table, data)
        if table == "rooms" and key:
            query("SELECT room_id FROM rooms WHERE room_id=%s FOR UPDATE", ids)
            if query(
                """SELECT FROM bookings WHERE room_id=%s AND status <> 'cancelled'
                AND check_out>current_date AND guests>%s""",
                (ids[0], values["capacity"]),
            ).fetchone():
                raise Problem("Брондау сыйымдылықтан асады.", 409)
    return jsonify(save(table, values, where, ids)), 200 if key else 201
