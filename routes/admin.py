from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from database.db import connect

bp = Blueprint('admin', __name__, url_prefix='/admin')


def guard():
    if session.get('role') != 'admin':
        abort(403)


def rows(query, values=()):
    db = connect()
    cur = db.cursor()
    try:
        cur.execute(query, values)
        return cur.fetchall()
    finally:
        cur.close()
        db.close()


def run(query, values=()):
    db = connect()
    cur = db.cursor()
    try:
        cur.execute(query, values)
        db.commit()
        return cur.rowcount
    except Exception:
        db.rollback()
        raise
    finally:
        cur.close()
        db.close()


@bp.get('/')
def dashboard():
    guard()
    stats = {}
    for key, query in (
        ('movies', 'SELECT COUNT(*) n FROM movies'),
        ('theatres', 'SELECT COUNT(*) n FROM theatres'),
        ('screens', 'SELECT COUNT(*) n FROM screens'),
        ('shows', "SELECT COUNT(*) n FROM shows WHERE status='scheduled'"),
        ('bookings', 'SELECT COUNT(*) n FROM bookings'),
        ('confirmed', "SELECT COUNT(*) n FROM bookings WHERE status='confirmed'"),
        ('cancelled', "SELECT COUNT(*) n FROM bookings WHERE status='cancelled'"),
        ('revenue', "SELECT COALESCE(SUM(amount),0) n FROM payments WHERE status='succeeded'"),
    ):
        stats[key] = rows(query)[0]['n']
    bookings = rows("SELECT b.booking_ref,u.full_name,m.title,b.status,b.total_amount,b.booked_at FROM bookings b JOIN users u ON b.user_id=u.user_id JOIN shows sh ON b.show_id=sh.show_id JOIN movies m ON sh.movie_id=m.movie_id ORDER BY b.booked_at DESC LIMIT 12")
    return render_template('admin.html', stats=stats, bookings=bookings)


@bp.route('/movies', methods=['GET', 'POST'])
def manage_movies():
    guard()
    if request.method == 'POST':
        try:
            run('INSERT INTO movies(title,description,genre,language,duration_minutes,release_date,poster_url,status) VALUES(?,?,?,?,?,?,?,?)',
                (request.form['title'].strip(), request.form['description'].strip(), request.form['genre'].strip(), request.form['language'].strip(), int(request.form['duration']), request.form['release_date'], request.form.get('poster_url') or None, request.form['status']))
            flash('Movie added.', 'success')
        except Exception:
            flash('Movie could not be saved. Check the fields and date.', 'error')
    return render_template('manage_movies.html', movies=rows('SELECT * FROM movies ORDER BY movie_id DESC'))


@bp.post('/movies/<int:mid>/edit')
def edit_movie(mid):
    guard()
    try:
        run('UPDATE movies SET title=?,description=?,genre=?,language=?,duration_minutes=?,release_date=?,poster_url=?,status=? WHERE movie_id=?',
            (request.form['title'].strip(), request.form['description'].strip(), request.form['genre'].strip(), request.form['language'].strip(), int(request.form['duration']), request.form['release_date'], request.form.get('poster_url') or None, request.form['status'], mid))
        flash('Movie updated.', 'success')
    except Exception:
        flash('Movie could not be updated. Check the fields and date.', 'error')
    return redirect(url_for('admin.manage_movies'))


@bp.post('/movies/<int:mid>/delete')
def delete_movie(mid):
    guard()
    try:
        run('DELETE FROM movies WHERE movie_id=?', (mid,))
        flash('Movie deleted.', 'success')
    except Exception:
        flash('This movie has shows or bookings and cannot be deleted.', 'error')
    return redirect(url_for('admin.manage_movies'))


@bp.route('/theatres', methods=['GET', 'POST'])
def theatres():
    guard()
    if request.method == 'POST':
        try:
            run('INSERT INTO theatres(name,city,address,active) VALUES(?,?,?,?)', (request.form['name'].strip(), request.form['city'].strip(), request.form['address'].strip(), int(request.form.get('active') == '1')))
            flash('Theatre added.', 'success')
        except Exception:
            flash('Theatre could not be added. Its name may already be used in that city.', 'error')
    return render_template('admin_theatres.html', theatres=rows('SELECT * FROM theatres ORDER BY city,name'))


@bp.post('/theatres/<int:tid>/edit')
def edit_theatre(tid):
    guard()
    try:
        run('UPDATE theatres SET name=?,city=?,address=?,active=? WHERE theatre_id=?', (request.form['name'].strip(), request.form['city'].strip(), request.form['address'].strip(), int(request.form.get('active') == '1'), tid))
        flash('Theatre updated.', 'success')
    except Exception:
        flash('Theatre could not be updated.', 'error')
    return redirect(url_for('admin.theatres'))


@bp.post('/theatres/<int:tid>/delete')
def delete_theatre(tid):
    guard()
    try:
        run('DELETE FROM theatres WHERE theatre_id=?', (tid,))
        flash('Theatre and its screens/seats deleted.', 'success')
    except Exception:
        flash('This theatre contains scheduled or booked shows and cannot be deleted.', 'error')
    return redirect(url_for('admin.theatres'))


@bp.route('/screens', methods=['GET', 'POST'])
def screens():
    guard()
    if request.method == 'POST':
        try:
            db = connect()
            cur = db.cursor()
            cur.execute('INSERT INTO screens(theatre_id,name) VALUES(?,?)', (int(request.form['theatre_id']), request.form['name'].strip()))
            screen_id = cur.lastrowid
            rows_count = max(1, min(20, int(request.form.get('rows', 6))))
            seats_per_row = max(1, min(30, int(request.form.get('seats_per_row', 10))))
            for row_index in range(rows_count):
                label = chr(65 + row_index) if row_index < 26 else f'R{row_index + 1}'
                for seat_number in range(1, seats_per_row + 1):
                    seat_type = 'premium' if row_index >= max(0, rows_count - 2) else 'regular'
                    cur.execute('INSERT INTO seats(screen_id,row_label,seat_number,seat_type) VALUES(?,?,?,?)', (screen_id, label, seat_number, seat_type))
            db.commit()
            flash(f'Screen added with {rows_count * seats_per_row} seats.', 'success')
        except Exception:
            if 'db' in locals():
                db.rollback()
            flash('Screen could not be added. Check the theatre and screen name.', 'error')
        finally:
            if 'cur' in locals():
                cur.close()
            if 'db' in locals():
                db.close()
    data = rows('SELECT sc.*,t.name theatre_name,t.city,(SELECT COUNT(*) FROM seats s WHERE s.screen_id=sc.screen_id) seat_count FROM screens sc JOIN theatres t ON t.theatre_id=sc.theatre_id ORDER BY t.city,t.name,sc.name')
    return render_template('admin_screens.html', screens=data, theatres=rows('SELECT theatre_id,name,city FROM theatres ORDER BY city,name'))


@bp.post('/screens/<int:sid>/edit')
def edit_screen(sid):
    guard()
    try:
        run('UPDATE screens SET theatre_id=?,name=? WHERE screen_id=?', (int(request.form['theatre_id']), request.form['name'].strip(), sid))
        flash('Screen updated.', 'success')
    except Exception:
        flash('Screen could not be updated.', 'error')
    return redirect(url_for('admin.screens'))


@bp.post('/screens/<int:sid>/delete')
def delete_screen(sid):
    guard()
    try:
        run('DELETE FROM screens WHERE screen_id=?', (sid,))
        flash('Screen deleted.', 'success')
    except Exception:
        flash('This screen has scheduled or booked shows and cannot be deleted.', 'error')
    return redirect(url_for('admin.screens'))


@bp.get('/screens/<int:sid>/seats')
def seats(sid):
    guard()
    screen = rows('SELECT sc.*,t.name theatre_name FROM screens sc JOIN theatres t ON t.theatre_id=sc.theatre_id WHERE sc.screen_id=?', (sid,))
    if not screen:
        abort(404)
    seat_rows = rows('SELECT s.*,EXISTS(SELECT 1 FROM booking_seats bs WHERE bs.seat_id=s.seat_id) booked FROM seats s WHERE s.screen_id=? ORDER BY s.row_label,s.seat_number', (sid,))
    return render_template('admin_seats.html', screen=screen[0], seats=seat_rows)


@bp.post('/screens/<int:sid>/seats')
def add_seats(sid):
    guard()
    try:
        row_label = request.form['row_label'].strip().upper()
        start = int(request.form.get('start', 1))
        end = int(request.form['end'])
        if not row_label or len(row_label) > 5 or start < 1 or end < start or end - start > 99:
            raise ValueError
        db = connect()
        cur = db.cursor()
        for number in range(start, end + 1):
            cur.execute('INSERT INTO seats(screen_id,row_label,seat_number,seat_type) VALUES(?,?,?,?)', (sid, row_label, number, request.form['seat_type']))
        db.commit()
        flash('Seats added.', 'success')
    except Exception:
        if 'db' in locals():
            db.rollback()
        flash('Seats could not be added. That row may already exist.', 'error')
    finally:
        if 'cur' in locals():
            cur.close()
        if 'db' in locals():
            db.close()
    return redirect(url_for('admin.seats', sid=sid))


@bp.post('/seats/<int:seat_id>/delete')
def delete_seat(seat_id):
    guard()
    found = rows('SELECT screen_id FROM seats WHERE seat_id=?', (seat_id,))
    if not found:
        abort(404)
    sid = found[0]['screen_id']
    try:
        run('DELETE FROM seats WHERE seat_id=?', (seat_id,))
        flash('Seat removed.', 'success')
    except Exception:
        flash('A seat referenced by a booking cannot be removed.', 'error')
    return redirect(url_for('admin.seats', sid=sid))


@bp.route('/shows', methods=['GET', 'POST'])
def shows():
    guard()
    if request.method == 'POST':
        try:
            starts_at = datetime.fromisoformat(request.form['starts_at'])
            run('INSERT INTO shows(movie_id,screen_id,starts_at,regular_price,premium_price,status) VALUES(?,?,?,?,?,?)', (int(request.form['movie_id']), int(request.form['screen_id']), starts_at, request.form['regular_price'], request.form['premium_price'], request.form['status']))
            flash('Show added.', 'success')
        except Exception:
            flash('Show could not be added. Check prices, date, and screen time conflicts.', 'error')
    show_rows = rows('SELECT sh.*,m.title,sc.name screen_name,t.name theatre_name,t.city FROM shows sh JOIN movies m ON sh.movie_id=m.movie_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id ORDER BY sh.starts_at DESC')
    screens_list = rows('SELECT sc.screen_id,sc.name,t.name theatre_name,t.city FROM screens sc JOIN theatres t ON t.theatre_id=sc.theatre_id WHERE t.active=1 ORDER BY t.city,t.name,sc.name')
    return render_template('admin_shows.html', shows=show_rows, movies=rows('SELECT movie_id,title FROM movies WHERE status <> \'archived\' ORDER BY title'), screens=screens_list)


@bp.post('/shows/<int:show_id>/edit')
def edit_show(show_id):
    guard()
    try:
        starts_at = datetime.fromisoformat(request.form['starts_at'])
        run('UPDATE shows SET movie_id=?,screen_id=?,starts_at=?,regular_price=?,premium_price=?,status=? WHERE show_id=?', (int(request.form['movie_id']), int(request.form['screen_id']), starts_at, request.form['regular_price'], request.form['premium_price'], request.form['status'], show_id))
        flash('Show updated.', 'success')
    except Exception:
        flash('Show could not be updated. Check prices, date, and screen time conflicts.', 'error')
    return redirect(url_for('admin.shows'))


@bp.post('/shows/<int:show_id>/delete')
def delete_show(show_id):
    guard()
    try:
        run('DELETE FROM shows WHERE show_id=?', (show_id,))
        flash('Show deleted.', 'success')
    except Exception:
        flash('This show has bookings and cannot be deleted; mark it cancelled instead.', 'error')
    return redirect(url_for('admin.shows'))


@bp.get('/bookings')
def bookings():
    guard()
    data = rows("SELECT b.booking_ref,b.booked_at,b.status,b.total_amount,u.full_name,u.email,m.title,sh.starts_at,t.name theatre_name,sc.name screen_name,GROUP_CONCAT(s.row_label || s.seat_number, ', ') seat_labels,(SELECT p.status FROM payments p WHERE p.booking_id=b.booking_id ORDER BY p.payment_id DESC LIMIT 1) payment_status FROM bookings b JOIN users u ON u.user_id=b.user_id JOIN shows sh ON sh.show_id=b.show_id JOIN movies m ON m.movie_id=sh.movie_id JOIN screens sc ON sc.screen_id=sh.screen_id JOIN theatres t ON t.theatre_id=sc.theatre_id LEFT JOIN booking_seats bs ON bs.booking_id=b.booking_id LEFT JOIN seats s ON s.seat_id=bs.seat_id GROUP BY b.booking_id ORDER BY b.booked_at DESC")
    return render_template('admin_bookings.html', bookings=data)
