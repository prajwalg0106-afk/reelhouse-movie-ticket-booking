# Reelhouse | Movie Ticket Booking System

A full-stack movie discovery and ticket booking web application built with **Python, Flask, SQLite, HTML, CSS, and JavaScript**. Reelhouse demonstrates the core flow of an online cinema booking platform: discover movies, view showtimes, select seats, confirm a booking, and manage cinema operations through an admin area.

<p align="center">
  <strong>Movie discovery · Interactive seat selection · Booking management · Admin dashboard</strong>
</p>

---

## Project overview

Reelhouse is designed to simplify the movie ticket booking experience. Customers can create an account, browse available movies, explore theatre showtimes, select seats, and review their bookings. Administrators can manage movie and theatre-related information through dedicated management pages.

> **Demo clarification:** Checkout is simulated for demonstration purposes. The application does not collect or process real payments.

## Key features

### Customer features
- User registration and login.
- Passwords stored using secure password hashing.
- Browse and filter movies by title, city, genre, and language.
- View movie details and available theatre showtimes.
- Interactive seat selection.
- Server-side seat-price calculation and booking validation.
- Booking confirmation, booking history, and eligible cancellation flow.

### Administration features
- Admin dashboard.
- Manage movies, theatres, screens, seats, and showtimes.
- View and manage booking and payment records.
- Dedicated administrator access controls.

### Database features
- SQLite database for simple local setup.
- Database schema and seed logic included in the repository.
- Starter movies, theatres, screens, seats, and showtimes are initialized by the application.

## Screenshots

The images below are **UI preview images** prepared for repository presentation. Replace them with screenshots captured from your own running application before presenting them as live application output.

| Home page | Movie listing |
|---|---|
| ![Home page](screenshots/01-homepage.png) | ![Movie listing](screenshots/02-movie-listing.png) |

| Seat selection | Sign in |
|---|---|
| ![Seat selection](screenshots/03-seat-selection.png) | ![Sign in](screenshots/04-sign-in.png) |

### Admin dashboard

![Admin dashboard](screenshots/05-admin-dashboard.png)

## Technology stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Backend framework | Flask |
| Frontend | HTML, CSS, JavaScript, Jinja templates |
| Database | SQLite |
| Form security | Flask-WTF / CSRF protection |
| Password security | Werkzeug password hashing |
| Local server | Flask development server |

## Run locally on Windows

### Prerequisites
- Python **3.12 or newer**.
- Git (optional, for cloning the repository).
- Internet access for installing Python dependencies for the first time.

### 1. Clone the repository

```powershell
git clone https://github.com/prajwalg0106-afk/reelhouse-movie-ticket-booking.git
cd reelhouse-movie-ticket-booking
```

### 2. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, you can skip activation and use `.venv\Scripts\python.exe` in place of `python` in the following commands.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the application

```powershell
python app.py
```

Open this address in your browser:

**http://127.0.0.1:5000**

You can also double-click `run_sqlite.bat`. Keep the terminal window open while using the application.

### 5. Create an administrator account

Stop the application, then run:

```powershell
python scripts\create_admin.py
```

Follow the prompts to create the admin account. Sign in using those credentials through the application's login page.

## Project structure

```text
reelhouse-movie-ticket-booking/
├── app.py                  # Flask application entry point
├── config.py               # Application configuration
├── database/               # SQLite connection and database seeding
├── routes/                 # Authentication, customer, and admin routes
├── templates/              # Jinja HTML templates
├── static/                 # CSS and JavaScript assets
├── scripts/                # Database and admin utility scripts
├── docs/                   # Booking flow, schema, ER diagram, test cases
├── screenshots/            # Project screenshots and UI previews
├── requirements.txt        # Python dependencies
├── schema.sql              # Database schema
├── seed.sql                # SQL seed examples
├── dbms_queries.sql        # DBMS practice queries
└── README.md
```

## Documentation

- [Booking flow](docs/booking-flow.md)
- [ER diagram](docs/er-diagram.md)
- [Database schema diagram](docs/schema-diagram.md)
- [Test cases](docs/test-cases.md)

## Configuration and safety notes

- The local SQLite database is created under `instance/` and is excluded from Git.
- Do not commit `.env`, credentials, API keys, or personal database files.
- `.env.example` contains example configuration keys; use your own secret key for any deployment.
- The Flask development server is intended for local development, not production hosting.
- For a production deployment, configure HTTPS, a strong secret key, secure cookies, and a managed database.

## Future improvements

- Integrate a payment gateway in sandbox mode.
- Add email or SMS booking notifications.
- Add automated tests for authentication, seat availability, booking, and admin workflows.
- Deploy using a production WSGI server and managed database.

## Author

**Prajwal G.**  
Information Science and Engineering  
Cambridge Institute of Technology, Bengaluru

---

If you find this project useful, consider giving the repository a star.
