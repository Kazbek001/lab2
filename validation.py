import io
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

from PIL import Image
from werkzeug.security import generate_password_hash


def today():
    return datetime.now(ZoneInfo("Asia/Almaty")).date()


class Problem(Exception):
    def __init__(self, message, status=400, fields=None):
        self.message, self.status, self.fields = message, status, fields or {}


def integer(value, maximum=2147483647):
    if not re.fullmatch(r"[0-9]{1,10}", str(value)) or not 1 <= int(value) <= maximum:
        raise Problem(f"1–{maximum} аралығындағы бүтін сан қажет.")
    return int(value)


def money(value, free=False):
    try:
        amount = Decimal(str(value))
        if (
            amount.is_finite()
            and 0 <= amount < 10**10
            and (free or amount)
            and amount.as_tuple().exponent >= -2
        ):
            return amount
    except InvalidOperation:
        pass
    raise Problem("Баға дұрыс емес.")


def dates(data, previous_start=None):
    try:
        start, end = (
            date.fromisoformat(str(data.get(k))) for k in ("check_in", "check_out")
        )
    except ValueError:
        raise Problem("Екі күнді де көрсетіңіз.")
    if (start < today() and start != previous_start) or end <= start:
        raise Problem(
            "Келу күні бүгіннен ерте болмауы керек. Кету күнін кейінірек таңдаңыз."
        )
    return start, end


def photo(upload):
    if not upload:
        raise ValueError
    raw = upload.read(2 * 1024**2 + 1)
    if len(raw) > 2 * 1024**2:
        raise ValueError
    with Image.open(io.BytesIO(raw), formats=["JPEG", "PNG"]) as image:
        if image.width * image.height > 12000000:
            raise ValueError
        image.thumbnail((800, 800))
        output = io.BytesIO()
        image.convert("RGB").save(output, "JPEG", quality=85)
        return output.getvalue()


def account(data, public=False, upload=None, editing=False):
    errors = {}
    row = {}
    for key in ("username", "email", "password", "confirm", "bio"):
        if not isinstance(data.get(key, ""), str):
            raise Problem("Мәтін қажет.")
    row["username"] = data.get("username", "").strip()
    row["email"] = data.get("email", "").strip().lower()
    if not 2 <= len(row["username"]) <= 60:
        errors["username"] = "2–60 таңба енгізіңіз."
    if len(row["email"]) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", row["email"]
    ):
        errors["email"] = "Email дұрыс емес."
    year = str(data.get("birth_year", ""))
    if not re.fullmatch("[0-9]{4}", year) or not 1900 <= int(year) < today().year - 18:
        errors["birth_year"] = "Жасыңыз 18-ден асуы керек."
    row["birth_year"] = year
    password = data.get("password", "")
    if (password or not editing) and (not password.strip() or len(password) > 256):
        errors["password"] = "Құпиясөз қажет (256 таңбаға дейін)."
    if public:
        if password != data.get("confirm"):
            errors["confirm"] = "Құпиясөздер сәйкес емес."
        # Bio and photo are optional; they are validated only when provided.
        bio = data.get("bio", "").strip()
        if len(bio) > 5000:
            errors["bio"] = "Ең көбі 5000 таңба."
        row["bio"] = bio or None
        row["photo"] = None
        if upload and upload.filename:
            try:
                row["photo"] = photo(upload)
            except (ValueError, OSError, SyntaxError, Image.DecompressionBombError):
                errors["photo"] = "JPEG немесе PNG, 2 МБ және 12 МП дейін."
    else:
        row["role"] = data.get("role")
        if row["role"] not in ("guest", "admin"):
            errors["role"] = "guest / admin"
    if errors:
        raise Problem("Өрістерді тексеріңіз.", fields=errors)
    if password:
        row["password_hash"] = generate_password_hash(password)
    return row


def inventory(table, data):
    room = table == "rooms"
    keys = (
        ("room_number", "room_type", "description", "image_url", "status")
        if room
        else ("name", "description")
    )
    row = {}
    for k in keys:
        value = data.get(k)
        if not isinstance(value, str) or not value.strip():
            raise Problem(f"{k} өрісін толтырыңыз.")
        row[k] = value.strip()
    if room:
        try:
            url = urlsplit(row["image_url"])
            if not re.fullmatch(
                r"/static/images/[a-z0-9-]+[.]jpg", row["image_url"]
            ) and (url.scheme != "https" or not url.hostname):
                raise ValueError
        except ValueError:
            raise Problem("HTTPS сурет сілтемесін енгізіңіз.")
        if row["status"] not in ("available", "maintenance"):
            raise Problem("available / maintenance")
        row["capacity"] = integer(data.get("capacity"), 100)
        row["price_per_night"] = money(data.get("price_per_night"))
    else:
        row["price"] = money(data.get("price"), free=True)
        if not isinstance(data.get("available"), bool):
            raise Problem("available мәні қажет.")
        row["available"] = data["available"]
    return row
