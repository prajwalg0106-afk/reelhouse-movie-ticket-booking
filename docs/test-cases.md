# Demo verification checklist

These are the main browser flows to check after starting the app with `run_sqlite.bat`. They are expectations, not a claim that a full end-to-end run has passed.

| # | Scenario | Expected result |
|---|---|---|
| 1 | Register a valid account | Account is saved with a password hash |
| 2 | Register with an email already used | Friendly error; no duplicate account |
| 3 | Sign in with valid details | Session starts and the name appears in the navigation |
| 4 | Sign in with invalid details | Generic sign-in error |
| 5 | Search/filter movies | Matching listings appear by title, city, genre, and language |
| 6 | Open a movie | Poster, details, theatre and upcoming showtimes appear |
| 7 | Select available seats | The seat map and calculated total appear |
| 8 | Complete simulated checkout | Booking, seat reservations, and payment record are saved |
| 9 | Open booking history | The signed-in customer's tickets appear |
| 10 | Cancel an eligible future booking | Booking is marked cancelled and seats are released |
| 11 | Open admin route as a customer | Access is denied |
| 12 | Manage a theatre, screen, show, or movie as admin | The updated record is saved and visible |

The local file is `instance/reelhouse.sqlite3`. The app creates starter records automatically on first launch.
