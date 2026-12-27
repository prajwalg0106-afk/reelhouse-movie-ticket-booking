```mermaid
erDiagram
 USERS { integer user_id PK; text email UK; text full_name; text role }
 MOVIES { integer movie_id PK; text title; text genre; text language; date release_date }
 THEATRES { integer theatre_id PK; text name; text city }
 SCREENS { integer screen_id PK; integer theatre_id FK; text name }
 SEATS { integer seat_id PK; integer screen_id FK; text row_label; integer seat_number; text seat_type }
 SHOWS { integer show_id PK; integer movie_id FK; integer screen_id FK; datetime starts_at; real regular_price; real premium_price }
 BOOKINGS { integer booking_id PK; text booking_ref UK; integer user_id FK; integer show_id FK; text status; real total_amount }
 BOOKING_SEATS { integer booking_seat_id PK; integer booking_id FK; integer show_id FK; integer seat_id FK; real unit_price }
 PAYMENTS { integer payment_id PK; integer booking_id FK; text status; real amount; text transaction_ref UK }
```
