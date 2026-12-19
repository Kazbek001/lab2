import io
import secrets
from datetime import date, timedelta
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from werkzeug.security import check_password_hash

headers = {"X-Qazer": "1"}
secret = secrets.token_urlsafe()
start = date.today() + timedelta(days=10)
stay = dict(
    room_id=1, guests=2, check_in=str(start), check_out=str(start + timedelta(days=2))
)


def register(c, name="sample", **changes):
    photo = io.BytesIO()
    Image.new("RGB", (12, 12)).save(photo, "PNG")
    photo.seek(0)
    fields = dict(
        username=name,
        email=name + "@example.org",
        password=secret,
        confirm=secret,
        birth_year="1990",
        bio="word " * 30,
        photo=(photo, "../../image.png"),
        role="admin",
    )
    fields.update(changes)
    return c.post("/api/register", data=fields, headers=headers)


def test_registration(hotel):
    app, db = hotel
    c = app.test_client()
    result = register(
        c,
        "X",
        email="bad",
        confirm="wrong",
        birth_year=str(date.today().year - 18),
        bio="x" * 5001,
        photo=(io.BytesIO(b"fake"), "x.jpg"),
    )
    assert set(result.json["fields"]) == {
        "username",
        "email",
        "confirm",
        "birth_year",
        "bio",
        "photo",
    }
    # Photo and bio are optional.
    assert register(c, "nophoto", photo=None, bio="").status_code == 201
    c.post("/api/logout", headers=headers)
    assert register(c, photo=(io.BytesIO(bytes(2097153)), "big.png")).status_code == 400
    assert register(c).status_code == 201
    assert register(c).status_code == 409
    saved, role = db.execute("SELECT password_hash,role FROM users").fetchone()
    assert role == "guest" and saved != secret and check_password_hash(saved, secret)
    assert c.get("/api/photo").data.startswith(b"\xff\xd8")


def test_access(hotel):
    app, db = hotel
    c = app.test_client()
    for path in ["/api/admin/users", "/api/bookings", "/api/photo"]:
        assert c.get(path).status_code == 401
    # The admin page itself redirects guests to the login page instead of showing JSON.
    assert c.get("/admin.html").status_code == 302
    assert c.get("/favicon.ico").status_code == 200
    assert c.get("/.env").status_code == 404
    assert c.post("/api/login", json={}).status_code == 403
    assert c.post("/api/login", headers=headers, json=[]).status_code == 400
    assert c.get("/api/nonexistent").is_json
    register(c)
    assert c.get("/admin.html").status_code == 302
    assert c.delete("/api/admin/users/1", headers=headers).status_code == 403
    c.post("/api/logout", headers=headers)
    for pwd, code in [("wrong", 401), (secret, 200)]:
        assert (
            c.post(
                "/api/login",
                headers=headers,
                json=dict(email="sample@example.org", password=pwd),
            ).status_code
            == code
        )
    assert c.get("/api/session").json["role"] == "guest"


def test_rooms_and_bookings(hotel):
    app, db = hotel
    c = app.test_client()
    register(c)
    assert len(c.get("/api/services").json) == 3
    assert len(c.get("/api/rooms").json) == 3
    assert len(c.get("/api/rooms?room_type=deluxe&price=75000").json) == 1
    assert c.get("/api/rooms?check_in=bad").status_code == 400

    def book(**changes):
        return c.post("/api/bookings", json=stay | changes, headers=headers)

    for invalid in [
        dict(guests=3),
        dict(check_out=str(start)),
        dict(check_out=str(start - timedelta(days=1))),
        dict(check_in="2000-01-01"),
        dict(guests=0),
    ]:
        assert book(**invalid).status_code == 400
    assert (
        book(total_price=1, user_id=999, status="cancelled").json["total_price"]
        == "98800.00"
    )
    assert book().status_code == 409
    assert not c.get("/api/rooms", query_string=stay).json
    assert (
        book(
            check_in=stay["check_out"], check_out=str(start + timedelta(days=3))
        ).status_code
        == 201
    )
    assert len(c.get("/api/bookings").json) == 2
    other = app.test_client()
    register(other, "Other")
    assert other.get("/api/bookings").json == []


def test_race(hotel):
    app, _ = hotel
    clients = [app.test_client(), app.test_client()]
    for i, c in enumerate(clients):
        register(c, "Guest" + str(i))
    with ThreadPoolExecutor(2) as pool:
        results = list(
            pool.map(
                lambda c: (
                    c.post("/api/bookings", headers=headers, json=stay).status_code
                ),
                clients,
            )
        )
    assert sorted(results) == [201, 409]


def test_admin(hotel):
    app, db = hotel
    c = app.test_client()
    register(c)
    db.execute("UPDATE users SET role='admin'")
    assert c.get("/admin.html").status_code == 200
    base = "/api/admin/"
    assert "password_hash" not in c.get(base + "users").json[0]
    records = [
        (
            "users",
            "2",
            dict(
                username="Demo",
                email="demo@example.org",
                password=secret,
                birth_year=1990,
                role="guest",
            ),
            dict(username="Test"),
        ),
        (
            "rooms",
            "4",
            dict(
                room_number="999",
                room_type="Suite",
                description="Test",
                price_per_night=54000,
                capacity=3,
                image_url="https://example.org/x.jpg",
                status="available",
            ),
            dict(capacity=4),
        ),
        (
            "services",
            "4",
            dict(name="Coffee", description="Black", price=500, available=True),
            dict(price=600),
        ),
        ("bookings", "1", stay | dict(user_id=2, room_id=4), dict(guests=4)),
        (
            "booking_services",
            "1,4",
            dict(booking_id=1, service_id=4, quantity=1),
            dict(quantity=2),
        ),
    ]
    for table, key, data, change in records:
        path = base + table
        assert c.post(path, json=data, headers=headers).status_code == 201
        assert (
            c.put(path + "/" + key, json=data | change, headers=headers).status_code
            == 200
        )
        row = c.get(path).json[-1]
        for k, v in change.items():
            assert row[k] == v or float(row[k]) == v
    assert c.delete(base + "users/2", headers=headers).status_code == 409
    assert c.delete(base + "services/4", headers=headers).status_code == 409
    for table, key, *_ in reversed(records):
        assert c.delete(base + table + "/" + key, headers=headers).status_code == 200


def test_cancelled_and_pending(hotel):
    app, db = hotel
    c = app.test_client()
    register(c)
    db.execute("UPDATE users SET role='admin'")
    payload = stay | dict(user_id=1, status="pending")
    path = "/api/admin/bookings"
    assert c.post(path, json=payload, headers=headers).status_code == 201
    assert c.post("/api/bookings", json=stay, headers=headers).status_code == 409
    db.execute("UPDATE rooms SET price_per_night=60000 WHERE room_id=1")
    saved = c.put(path + "/1", json=payload | dict(status="cancelled"), headers=headers)
    assert saved.json["total_price"] == "98800.00"
    assert (
        c.post("/api/bookings", json=stay, headers=headers).json["total_price"]
        == "120000.00"
    )
