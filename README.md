# Reelhouse — Movie Ticket Booking

Reelhouse is a Flask movie discovery and ticket booking project. It stores accounts, bookings, seat reservations, theatre information, and simulated payments in a local SQLite database. You do not need MySQL, an Oracle account, or a database server.

## Run it on Windows

1. Install Python 3.12 or newer if it is not already installed.
2. Double-click `run_sqlite.bat` (or `run_demo.bat`, which now starts the same persistent app).
3. Keep the black command window open and visit [http://127.0.0.1:5000](http://127.0.0.1:5000).
4. Choose **Join us** to create an account, then choose a movie, theatre showtime, and seats. The booking is saved to your SQLite file.

The database file is `instance/reelhouse.sqlite3`. The app creates it and adds starter movies, theatres, screens, seats, and showtimes the first time it starts. Your account and booking data remain there when you close the app. Do not delete that file if you want to keep the data.

The project dependencies install the first time you run the batch file, so that launch needs internet access. After they are installed, the app runs locally.

## Features

- Account registration and sign in with hashed passwords.
- Search and filter movies by title, city, genre, and language.
- Poster cards, movie details, nearby showtimes, and seat maps.
- Server-priced seat booking, saved ticket history, and eligible cancellations.
- A simulated checkout flow; it does not charge a real payment method.
- Admin dashboards and management pages for movies, theatres, screens, seats, showtimes, bookings, and payment records.
- Eighteen starter movie listings with poster images, including recent 2025 releases.

## Admin account

To create the administrator account, stop the app, open PowerShell in the project folder, and run:

```powershell
.\.venv\Scripts\python.exe scripts\create_admin.py
```

The script asks for the administrator's name, email, and password. Sign in to that account from the normal sign-in page.

## Database files

- `schema.sql` defines the SQLite tables and constraints.
- `database/seed.py` adds starter records and creates showtimes relative to the date the app first runs.
- `instance/reelhouse.sqlite3` is generated locally and excluded from Git.
- `dbms_queries.sql` contains SQLite examples for joins, grouping, subqueries, updates, transactions, DDL, and index inspection.

This local SQLite version is intended for the project demo. If you deploy the app for multiple people later, move the live database to a hosted server database such as PostgreSQL; a local SQLite file does not automatically travel with a hosted web service.
