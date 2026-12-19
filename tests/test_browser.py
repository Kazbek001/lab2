from threading import Thread
from datetime import date, timedelta
import secrets
import os
from pathlib import Path
import pytest
from werkzeug.serving import make_server


def test_browser(hotel):
    browser_api = pytest.importorskip("playwright.sync_api")
    app, db = hotel
    server = make_server("127.0.0.1", 0, app, threaded=True)
    Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    try:
        with browser_api.sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
            page = browser.new_page(viewport={"width": 390, "height": 844})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(4000)
            page.route("https://api.open-meteo.com/**", lambda r: r.abort())
            page.goto(url)
            page.wait_for_selector("#cards a")
            page.wait_for_function(
                "Array.from(document.querySelectorAll('#cards img')).every(img => img.naturalWidth > 0)"
            )
            page.wait_for_selector('#weather:has-text("қолжетімсіз")')
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            # JS design switch keeps the content on topic and changes the look.
            page.route("https://open.er-api.com/**", lambda r: r.abort())
            page.click("#theme-toggle")
            assert page.evaluate("document.body.classList.contains('theme-evening')")
            assert "кешкі" in page.text_content(".hero h1").lower()
            page.click("#theme-toggle")
            assert not page.evaluate("document.body.classList.contains('theme-evening')")
            for name, n in [("check_in", 5), ("check_out", 7)]:
                page.fill(f"[name={name}]", str(date.today() + timedelta(days=n)))
            page.click(".booking-form button")
            page.locator("#cards a").first.click()
            page.click("#reserve button")
            page.click("#signup")
            page.click("#register button")
            page.wait_for_selector("small:not(:empty)")
            pwd = secrets.token_urlsafe()
            for name, value in dict(
                username="Example",
                email="example@example.org",
                birth_year="1990",
                password=pwd,
                confirm=pwd,
                bio="hello " * 30,
            ).items():
                page.fill(f"[name={name}]", value)
            page.set_input_files(
                "[name=photo]", next(Path("static/images").glob("*.jpg"))
            )
            page.click("#register button")
            page.wait_for_selector('#reserve button:has-text("Брондау")')
            page.click("#reserve button")
            page.wait_for_selector('#status:has-text("расталды")')
            page.goto(url + "/account.html")
            page.wait_for_selector("#history article")
            page.click("#logout")
            page.fill("#login [name=email]", "example@example.org")
            page.fill("#login [name=password]", pwd)
            page.click("#login button")
            page.wait_for_selector("#history article")
            db.execute("UPDATE users SET role='admin'")
            page.set_viewport_size({"width": 1366, "height": 900})
            page.goto(url + "/admin.html")
            page.wait_for_selector("#records tbody tr")
            page.select_option("#resource", "services")
            page.fill("[name=name]", "Coffee")
            page.fill("[name=description]", "Espresso")
            page.fill("[name=price]", "1000")
            page.click("#editor button")
            row = page.locator('tr:has-text("Coffee")')
            row.locator("button").first.click()
            page.fill("[name=price]", "800")
            page.locator("#editor button").first.click()
            page.wait_for_selector('tr:has-text("Coffee"):has-text("800.00")')
            page.on("dialog", lambda d: d.accept())
            row.locator("button").last.click()
            page.wait_for_selector('#status:has-text("Сақталды")')
            assert row.count() == 0
            page.goto(url + "/services.html")
            page.wait_for_selector("#cards article")
            assert not errors
            browser.close()
    finally:
        server.shutdown()
