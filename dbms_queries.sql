-- SQLite examples for the Reelhouse database (open instance/reelhouse.sqlite3).
-- 1: Distinct genres
SELECT DISTINCT genre FROM movies ORDER BY genre;
-- 2: Current catalogue
SELECT title,genre,language,release_date FROM movies WHERE status IN ('showing','upcoming') ORDER BY release_date;
-- 3: Search by title
SELECT movie_id,title FROM movies WHERE title LIKE '%Spider%';
-- 4: Shows with movie, theatre and screen
SELECT m.title,t.name theatre,sc.name screen,sh.starts_at FROM shows sh JOIN movies m ON sh.movie_id=m.movie_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id ORDER BY sh.starts_at;
-- 5: Movies including those without shows
SELECT m.title,COUNT(sh.show_id) show_count FROM movies m LEFT JOIN shows sh ON sh.movie_id=m.movie_id GROUP BY m.movie_id,m.title;
-- 6: Theatres and screens, including theatres without screens
SELECT t.name theatre,sc.name screen FROM theatres t LEFT JOIN screens sc ON sc.theatre_id=t.theatre_id ORDER BY t.name;
-- 7: Booking count and amount by status
SELECT status,COUNT(*) bookings,SUM(total_amount) amount FROM bookings GROUP BY status;
-- 8: Status buckets with more than two bookings
SELECT status,COUNT(*) n FROM bookings GROUP BY status HAVING COUNT(*)>2;
-- 9: Average movie duration
SELECT AVG(duration_minutes) average_minutes FROM movies;
-- 10: Customers with confirmed bookings
SELECT full_name,email FROM users WHERE user_id IN (SELECT user_id FROM bookings WHERE status='confirmed');
-- 11: Seats in each screen
SELECT sc.name,COUNT(s.seat_id) capacity FROM screens sc LEFT JOIN seats s ON s.screen_id=sc.screen_id GROUP BY sc.screen_id,sc.name;
-- 12: Revenue by theatre
SELECT t.name,SUM(p.amount) successful_amount FROM payments p JOIN bookings b ON p.booking_id=b.booking_id JOIN shows sh ON b.show_id=sh.show_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id WHERE p.status='succeeded' GROUP BY t.theatre_id,t.name;
-- 13: Bookings with customer and movie
SELECT b.booking_ref,u.full_name,m.title,b.status FROM bookings b JOIN users u ON b.user_id=u.user_id JOIN shows sh ON b.show_id=sh.show_id JOIN movies m ON sh.movie_id=m.movie_id;
-- 14: Ticket seat details
SELECT b.booking_ref,s.row_label,s.seat_number,s.seat_type,bs.unit_price FROM booking_seats bs JOIN bookings b ON bs.booking_id=b.booking_id JOIN seats s ON bs.seat_id=s.seat_id ORDER BY b.booking_ref,s.row_label,s.seat_number;
-- 15: Shows priced above average
SELECT show_id,regular_price FROM shows WHERE regular_price>(SELECT AVG(regular_price) FROM shows);
-- 16: Booking/payment status reconciliation
SELECT b.booking_ref,b.status booking_status,p.status payment_status,p.amount FROM bookings b LEFT JOIN payments p ON p.booking_id=b.booking_id;
-- 17: Most booked movies
SELECT m.title,COUNT(bs.booking_seat_id) tickets FROM movies m JOIN shows sh ON sh.movie_id=m.movie_id JOIN booking_seats bs ON bs.show_id=sh.show_id GROUP BY m.movie_id,m.title ORDER BY tickets DESC;
-- 18: Update sample theatre city (DML update)
UPDATE theatres SET city=city WHERE theatre_id=1;
-- 19: Insert and remove a demonstration theatre record
INSERT INTO theatres(name,city,address) VALUES('DBMS Demo Hall','Bengaluru','Temporary lab row');
DELETE FROM theatres WHERE name='DBMS Demo Hall' AND city='Bengaluru';
-- 20: Transaction demonstration; rollback leaves no test row
BEGIN;
INSERT INTO theatres(name,city,address) VALUES('Rollback Demo Hall','Bengaluru','Temporary transaction row');
ROLLBACK;
-- 21: DDL demonstration: create/add/drop temporary table
DROP TABLE IF EXISTS dbms_ddl_demo;
CREATE TABLE dbms_ddl_demo(id INTEGER PRIMARY KEY);
ALTER TABLE dbms_ddl_demo ADD COLUMN note TEXT;
DROP TABLE dbms_ddl_demo;
-- 22: Index inspection
PRAGMA index_list('booking_seats');
