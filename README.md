# QAZER HOTEL · Almaty

The course project runs from this lab2 directory. Flask serves the hotel pages and JSON API. Use Flask for the final project because a static server cannot handle authentication or PostgreSQL requests. The original exercises remain accessible from the footer.

## Local setup

Use Python 3.11 or 3.12, PostgreSQL 15 or later and pgAdmin 4. PostgreSQL must be running. pgAdmin is the management client.

1. In pgAdmin connect to your local PostgreSQL server. Under Login/Group Roles create a login role such as qazer_app, set a private password and leave superuser privileges off. Under Databases choose Create → Database, enter **qazer_hotel**, choose this role as owner and save.
2. Connect as the owner and open Query Tool for qazer_hotel. Open and execute **database/schema.sql** first. Then open and execute **database/seed.sql** once. Use a fresh database. Refresh Schemas → public → Tables. Expect five tables, three rooms, three services and no predefined passwords or customers. The GiST constraint uses built-in range types.
3. In the lab2 directory set up a virtual environment. On macOS or Linux run

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
~~~

On Windows PowerShell use

~~~powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
~~~

4. Paste the generated value into SECRET_KEY in .env. Set PGUSER and PGPASSWORD to the database owner's login. Confirm PGHOST, PGPORT and PGDATABASE against pgAdmin. Quote values containing spaces or #. Existing process environment variables take priority. Keep .env private. For HTTPS set COOKIE_SECURE=1. Leave it at 0 for localhost HTTP.
5. Start the development server with the following command and open http://127.0.0.1:5000/ in a browser.

~~~sh
python -m flask --app app run
~~~

Run `python check_setup.py` to diagnose .env, the PostgreSQL login, tables and permissions. With Flask running, http://127.0.0.1:5000/api/health shows the connected database and row counts. Always open the site through Flask, not through an IDE preview (localhost:63342) or by double-clicking a file. If the API returns 503, check PostgreSQL and your .env login. If the server cannot find tables, confirm you ran the scripts against the same database and schema. Restart Flask after changing .env.

## Demonstration and sitemap

- **/** or **index.html** shows the original hotel, date search, database room cards and Almaty weather. The **🌙 Кешкі дизайн** button (static/hotel.js, requirement 2.1) switches the page to an evening design: colours, fonts, the hero image, card and button sizes and the hero texts change, while the navy and gold QAZER identity and hotel content stay. The choice is remembered in the browser. **about.html** and **contact.html** keep the hotel information and layout exercises. The contact form remains a visual exercise without mail delivery.
- **rooms.html** shows each nightly price also in USD and EUR from the public ExchangeRate-API (https://open.er-api.com/v6/latest/KZT, no key). If it is unreachable the page shows a short notice and keeps working.
- **rooms.html** accepts optional type, maximum nightly rate, guests and a date pair. Expand Толығырақ. Select Брондау to open **checkout.html**. With two nights in the seeded Standard Room the expected room charge is 98,800 ₸. No card details or payment are collected.
- **account.html** (Кабинет) handles login by email, logout and personal history. Follow Тіркелу to **registration.html**. Use fictitious data. Required fields are name, email, password with confirmation and birth year (older than 18). The photo and the short bio are optional; a photo, if chosen, must be JPEG or PNG up to 2 MiB and 12 megapixels. Try a one-character name, a bad email, mismatched passwords and an age of 18 to see the JavaScript and server checks. Use a unique email. Registration signs you in and resumes the selected stay. Age is calculated as Almaty calendar year minus birth year. A birth year alone cannot verify the exact birthday.
- Confirm the reservation and check the number in Кабинет. Try the same dates again. Search excludes the occupied room and the API rejects a conflicting submission. A second guest sees only their own history.
- **services.html** displays available services and prices. Expand the CSS exercise below it. Additional services are managed separately by staff. The booking total covers accommodation only.
- **javascript.html** and **script.js** retain Practice 4. **interactive.html** and **task5.js** demonstrate DOM updates, images, fonts, colors and size changes. **practice-registration.html** is the original Practice 5 local profile exercise. Enter only dummy values there. **users.html** and **posts.html** retain the JSONPlaceholder exercises. See README_Task5.md.
- **admin.html** provides all five editors. Access is checked on the server.

## First administrator and CRUD demonstration

Register a dedicated demonstration account normally. In pgAdmin as database owner, verify its ID and email with the first query. Replace both example identifiers in the second query with the verified values. Check that exactly one row is returned. Never promote an unverified public signup.

~~~sql
SELECT user_id, username, email, role FROM users ORDER BY user_id;
UPDATE users SET role = 'admin'
WHERE user_id = 1 AND email = 'your-verified-demo@example.org'
RETURNING user_id, role;
~~~

Refresh Кабинет and open Әкімші панелі. The server reads the current role on every protected request. The editor blocks changes to your own administrator record. Public registration always creates guests.

1. Select users, create a guest, inspect its ID and edit the username. Leaving the edit password blank preserves its hash. Staff-created accounts require the core credentials and birth year. Photos and biographies are collected on public registration.
2. Add a room with a unique number, capacity, positive nightly price, an HTTPS photo URL and available status. Edit its price. Add a service and edit its availability.
3. Add a booking using the new guest and room IDs, future dates, guests and pending status. Edit it to confirmed. Check the computed total. Changing dates or rooms recalculates the total. Other edits preserve the original amount.
4. In booking_services enter the booking and service IDs and a positive quantity. Edit the quantity. Try deleting the linked service to see a conflict. Delete the link, booking, service, room and test guest in that order. Deleting a booking also removes its service links. Referenced rooms, users and services are protected.
5. Refresh the tables in pgAdmin to verify actual writes. Use browser developer tools → Network to inspect Fetch responses.

## Architecture

HTML5 pages load local Bootstrap 5.3.8 CSS and the existing style.css for Grid, Flexbox and responsive rules. static/hotel.js handles forms, filters and Fetch feedback. static/admin.js builds forms from a fixed field list. app.py serves an explicit page list, checks sessions and roles, validates with validation.py, and executes parameterized psycopg queries. SQL identifiers come from server-defined lists. Each request uses one lazy connection. Successful responses commit and closing the connection rolls back unfinished transactions.

Werkzeug hashes passwords with scrypt. The signed HttpOnly session carries the user ID. Mutations require the X-Qazer header set to 1 with no cross-origin permissions. Uploaded filenames are discarded. Pillow decodes and re-encodes photos as bounded JPEG data stored in users.photo. Only the account owner can fetch their photo. API responses exclude password hashes.

- GET /api/rooms and /api/services provide public catalogues.
- POST /api/register accepts multipart form data. POST /api/login and /api/logout handle sessions. GET /api/session returns the current account or null. GET /api/photo returns image bytes.
- GET and POST /api/bookings read and create stays for the signed-in user. Flask derives ownership and pricing. Room row locks protect capacity checks. PostgreSQL excludes overlapping pending and confirmed bookings using half-open intervals. Checkout day is free for another arrival.
- GET and POST /api/admin/{table} list and create records. PUT and DELETE /api/admin/{table}/{id} update and remove them. For booking_services use booking_id,service_id as a comma-separated pair. Errors include a message and optional field feedback.
- The home page calls [Open-Meteo](https://open-meteo.com/en/docs) directly with no API key. [Exact Almaty request](https://api.open-meteo.com/v1/forecast?latitude=43.2389&longitude=76.8897&current=temperature_2m,wind_speed_10m&timezone=Asia%2FAlmaty). The widget handles timeouts and bad responses independently of search. Original Unsplash images are cached under static/images using their photo IDs. Bootstrap's license is in static/bootstrap-LICENSE.

## Entity relationships

~~~mermaid
erDiagram
    users ||--o{ bookings : makes
    rooms ||--o{ bookings : hosts
    bookings ||--o{ booking_services : includes
    services ||--o{ booking_services : supplies
    users {
        int user_id PK
        varchar username UK
        varchar email UK
        text password_hash
        smallint birth_year
        text role
        text bio
        bytea photo
        timestamptz created_at
    }
    rooms {
        int room_id PK
        varchar room_number UK
        varchar room_type
        text description
        numeric price_per_night
        int capacity
        text image_url
        text status
    }
    bookings {
        int booking_id PK
        int user_id FK
        int room_id FK
        date check_in
        date check_out
        int guests
        numeric total_price
        text status
        timestamptz created_at
    }
    services {
        int service_id PK
        varchar name UK
        text description
        numeric price
        boolean available
    }
    booking_services {
        int booking_id PK, FK
        int service_id PK, FK
        int quantity
    }
~~~

## Automated checks

Create a separate qazer_test database in pgAdmin owned by the same login. Tests create and drop a randomly named schema there for each case. Run from lab2 with the virtual environment active.

~~~sh
python -m pip install pytest playwright
python -m playwright install chromium
export QAZER_TEST_DB=qazer_test
python -m pytest -q
~~~

In PowerShell replace the export line with `$env:QAZER_TEST_DB="qazer_test"`. To use an installed Chromium, set CHROMIUM to its executable path. Tests skip without a test database ending in _test. Browser coverage requires Playwright. The browser test deliberately blocks weather to verify the fallback. Check the live widget separately with internet access. This is a local teaching project. Use a production WSGI server, HTTPS, login rate limits and managed secrets before internet deployment.
