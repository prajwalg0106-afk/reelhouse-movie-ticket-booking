```mermaid
erDiagram
 USERS ||--o{ BOOKINGS : places
 MOVIES ||--o{ SHOWS : schedules
 THEATRES ||--o{ SCREENS : contains
 SCREENS ||--o{ SEATS : contains
 SCREENS ||--o{ SHOWS : hosts
 SHOWS ||--o{ BOOKINGS : booked_for
 BOOKINGS ||--|{ BOOKING_SEATS : contains
 SEATS ||--o{ BOOKING_SEATS : selected
 BOOKINGS ||--o{ PAYMENTS : has
```
