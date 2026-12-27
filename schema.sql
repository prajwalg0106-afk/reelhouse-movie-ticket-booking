CREATE TABLE IF NOT EXISTS users (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  email TEXT NOT NULL COLLATE NOCASE UNIQUE,
  phone TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'customer' CHECK(role IN ('customer','admin')),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS movies (
  movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  genre TEXT NOT NULL,
  language TEXT NOT NULL,
  duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
  release_date DATE NOT NULL,
  poster_url TEXT,
  banner_url TEXT,
  status TEXT NOT NULL DEFAULT 'showing' CHECK(status IN ('showing','upcoming','archived')),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_movie_discovery ON movies(status,genre,language,release_date);
CREATE UNIQUE INDEX IF NOT EXISTS idx_movie_title_unique ON movies(title COLLATE NOCASE);
CREATE TABLE IF NOT EXISTS theatres (
  theatre_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  city TEXT NOT NULL,
  address TEXT NOT NULL,
  active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
  UNIQUE(name,city)
);
CREATE TABLE IF NOT EXISTS screens (
  screen_id INTEGER PRIMARY KEY AUTOINCREMENT,
  theatre_id INTEGER NOT NULL REFERENCES theatres(theatre_id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  UNIQUE(theatre_id,name)
);
CREATE TABLE IF NOT EXISTS seats (
  seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
  screen_id INTEGER NOT NULL REFERENCES screens(screen_id) ON DELETE CASCADE,
  row_label TEXT NOT NULL,
  seat_number INTEGER NOT NULL CHECK(seat_number > 0),
  seat_type TEXT NOT NULL DEFAULT 'regular' CHECK(seat_type IN ('regular','premium')),
  UNIQUE(screen_id,row_label,seat_number)
);
CREATE TABLE IF NOT EXISTS shows (
  show_id INTEGER PRIMARY KEY AUTOINCREMENT,
  movie_id INTEGER NOT NULL REFERENCES movies(movie_id) ON DELETE RESTRICT,
  screen_id INTEGER NOT NULL REFERENCES screens(screen_id) ON DELETE RESTRICT,
  starts_at DATETIME NOT NULL,
  regular_price REAL NOT NULL CHECK(regular_price >= 0),
  premium_price REAL NOT NULL CHECK(premium_price >= regular_price),
  status TEXT NOT NULL DEFAULT 'scheduled' CHECK(status IN ('scheduled','cancelled','completed')),
  UNIQUE(screen_id,starts_at)
);
CREATE INDEX IF NOT EXISTS idx_show_discovery ON shows(movie_id,starts_at,status);
CREATE TABLE IF NOT EXISTS bookings (
  booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
  booking_ref TEXT NOT NULL UNIQUE,
  user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE RESTRICT,
  show_id INTEGER NOT NULL REFERENCES shows(show_id) ON DELETE RESTRICT,
  booked_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','confirmed','cancelled','failed')),
  total_amount REAL NOT NULL CHECK(total_amount >= 0)
);
CREATE INDEX IF NOT EXISTS idx_booking_user ON bookings(user_id,booked_at);
CREATE INDEX IF NOT EXISTS idx_booking_show ON bookings(show_id,status);
CREATE TABLE IF NOT EXISTS booking_seats (
  booking_seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
  booking_id INTEGER NOT NULL REFERENCES bookings(booking_id) ON DELETE CASCADE,
  show_id INTEGER NOT NULL REFERENCES shows(show_id) ON DELETE RESTRICT,
  seat_id INTEGER NOT NULL REFERENCES seats(seat_id) ON DELETE RESTRICT,
  unit_price REAL NOT NULL CHECK(unit_price >= 0),
  UNIQUE(show_id,seat_id),
  UNIQUE(booking_id,seat_id)
);
CREATE TABLE IF NOT EXISTS payments (
  payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
  booking_id INTEGER NOT NULL REFERENCES bookings(booking_id) ON DELETE RESTRICT,
  method TEXT NOT NULL CHECK(method IN ('demo_wallet','demo_cash','demo_card')),
  amount REAL NOT NULL CHECK(amount >= 0),
  status TEXT NOT NULL CHECK(status IN ('pending','succeeded','failed','refunded')),
  transaction_ref TEXT UNIQUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_payment_status ON payments(status,created_at);
