# QAZER final project plan

The main branch has 18 files including IDE metadata, a wireframe, Kazakh hotel pages, Russian exercises, two coursework scripts, CSS and Task 5 notes. The home search and room selection use browser state, checkout simulates payment and the registration exercise saves a local profile. There is no server, database or automated test suite.

| Exam section | Implementation |
|---|---|
|1, 13, 14|Keep existing paths, branding, script.js, task5.js and exercise pages. Retain the original registration exercise as practice-registration.html. Work locally in lab2.|
|2–3|requirements.txt, .env.example, database/schema.sql and database/seed.sql for Flask, psycopg and five PostgreSQL tables with original hotel content.|
|4–5|app.py and validation.py for sessions, uploads, role checks and JSON errors. registration.html and account.html for forms and history.|
|6|index.html, rooms.html, checkout.html, hotel.js and app.py for inventory, availability, capacity and server totals. Enforce exclusivity in SQL.|
|7|admin.html, admin.js and app.py for restricted CRUD including composite keys.|
|8–9|hotel.js and services.html for Fetch, status feedback and Open-Meteo Almaty weather.|
|10|Bootstrap CSS, style.css, existing interactive.html and task5.js for responsive layout and visual changes.|
|11|README.md for pgAdmin, configuration, architecture, sitemap, Mermaid and demonstration.|
|12|tests/ for fresh database, API, permissions, CRUD and browser flows. Report actual results and limitations.|
