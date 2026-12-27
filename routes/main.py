from datetime import timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, current_app
from database.db import connect
from routes import demo_data
bp=Blueprint('main',__name__)
@bp.get('/')
def index():
 if current_app.config['DEMO_MODE']:
  return render_template('index.html',movies=[m for m in demo_data.MOVIES if m['status']=='showing'])
 db=connect(); cur=db.cursor(); cur.execute("SELECT * FROM movies WHERE status='showing' ORDER BY release_date DESC"); movies=cur.fetchall(); cur.close(); db.close(); return render_template('index.html',movies=movies)
@bp.get('/movies')
def movies():
 q=request.args.get('q','').strip(); genre=request.args.get('genre','').strip(); language=request.args.get('language','').strip(); city=request.args.get('city','').strip()
 if current_app.config['DEMO_MODE']:
  rows=[m for m in demo_data.MOVIES if m['status'] in ('showing','upcoming') and (not q or q.casefold() in m['title'].casefold()) and (not genre or genre==m['genre']) and (not language or language==m['language']) and (not city or any(s['movie_id']==m['movie_id'] and s['city']==city for s in demo_data.SHOWS))]
  return render_template('movies.html',movies=rows,q=q,genre=genre,language=language,city=city,genres=sorted({m['genre'] for m in demo_data.MOVIES}),languages=sorted({m['language'] for m in demo_data.MOVIES}),cities=sorted({s['city'] for s in demo_data.SHOWS}))
 db=connect(); cur=db.cursor(); sql="SELECT DISTINCT m.* FROM movies m WHERE m.status IN ('showing','upcoming')"; vals=[]
 if q: sql+=' AND m.title LIKE ?'; vals.append('%'+q+'%')
 if genre: sql+=' AND m.genre=?'; vals.append(genre)
 if language: sql+=' AND m.language=?'; vals.append(language)
 if city: sql+=' AND EXISTS(SELECT 1 FROM shows sh JOIN screens sc ON sc.screen_id=sh.screen_id JOIN theatres t ON t.theatre_id=sc.theatre_id WHERE sh.movie_id=m.movie_id AND sh.status=\'scheduled\' AND sh.starts_at>datetime(\'now\',\'localtime\') AND t.city=?)'; vals.append(city)
 sql+=' ORDER BY m.release_date DESC'; cur.execute(sql,vals); movie_rows=cur.fetchall(); cur.execute('SELECT DISTINCT genre FROM movies ORDER BY genre'); genres=[r['genre'] for r in cur.fetchall()]; cur.execute('SELECT DISTINCT language FROM movies ORDER BY language'); languages=[r['language'] for r in cur.fetchall()]; cur.execute('SELECT DISTINCT city FROM theatres WHERE active=1 ORDER BY city'); cities=[r['city'] for r in cur.fetchall()]; cur.close(); db.close(); return render_template('movies.html',movies=movie_rows,q=q,genre=genre,language=language,city=city,genres=genres,languages=languages,cities=cities)
@bp.get('/movie/<int:movie_id>')
def details(movie_id):
 if current_app.config['DEMO_MODE']:
  movie=demo_data.movie(movie_id)
  if not movie: abort(404)
  return render_template('details.html',movie=movie,shows=[s for s in demo_data.SHOWS if s['movie_id']==movie_id])
 db=connect(); cur=db.cursor(); cur.execute('SELECT * FROM movies WHERE movie_id=?',(movie_id,)); movie=cur.fetchone()
 if not movie: cur.close(); db.close(); abort(404)
 cur.execute("SELECT sh.show_id,sh.starts_at,sh.regular_price,sh.premium_price,sc.name screen_name,t.name theatre_name,t.city FROM shows sh JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id WHERE sh.movie_id=? AND sh.status='scheduled' AND sh.starts_at>datetime('now','localtime') ORDER BY sh.starts_at",(movie_id,)); shows=cur.fetchall(); cur.close(); db.close(); return render_template('details.html',movie=movie,shows=shows)
@bp.get('/show/<int:show_id>/seats')
def seats(show_id):
 if current_app.config['DEMO_MODE']:
  show=demo_data.show(show_id)
  if not show: abort(404)
  return render_template('seats.html',show=show,seats=demo_data.seats_for(show_id,session.get('demo_bookings',[])))
 db=connect(); cur=db.cursor(); cur.execute("SELECT sh.*,m.title,sc.name screen_name,t.name theatre_name FROM shows sh JOIN movies m ON sh.movie_id=m.movie_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id WHERE sh.show_id=? AND sh.status='scheduled' AND sh.starts_at>datetime('now','localtime')",(show_id,)); show=cur.fetchone()
 if not show: cur.close(); db.close(); abort(404)
 cur.execute('SELECT s.seat_id,s.row_label,s.seat_number,s.seat_type,bs.seat_id IS NOT NULL booked FROM seats s LEFT JOIN booking_seats bs ON bs.seat_id=s.seat_id AND bs.show_id=? WHERE s.screen_id=? ORDER BY s.row_label,s.seat_number',(show_id,show['screen_id'])); rows=cur.fetchall(); cur.close(); db.close(); return render_template('seats.html',show=show,seats=rows)
@bp.post('/book')
def book():
 if not session.get('user_id'): return redirect(url_for('auth.login',next=url_for('main.seats',show_id=request.form.get('show_id',type=int) or 0)))
 show_id=request.form.get('show_id',type=int); ids=request.form.getlist('seat_ids',type=int); method=request.form.get('method','demo_wallet'); failed=request.form.get('outcome')=='fail'
 if not show_id or not ids or len(ids)>10 or len(ids)!=len(set(ids)): flash('Select 1 to 10 unique seats.','error'); return redirect(url_for('main.seats',show_id=show_id or 0))
 if current_app.config['DEMO_MODE']:
  show=demo_data.show(show_id); all_seats=demo_data.seats_for(show_id,session.get('demo_bookings',[])); picked=[s for s in all_seats if s['seat_id'] in ids]
  if not show or len(picked)!=len(ids) or any(s['booked'] for s in picked): flash('A selected seat is no longer available. Please choose again.','error'); return redirect(url_for('main.seats',show_id=show_id))
  if failed: flash('Demo payment failed. No booking or seats were saved.','error'); return redirect(url_for('main.seats',show_id=show_id))
  import secrets
  total=sum(show['premium_price'] if s['seat_type']=='premium' else show['regular_price'] for s in picked)
  booking={'booking_ref':secrets.token_hex(6).upper(),'show_id':show_id,'title':show['title'],'starts_at':show['starts_at'],'theatre_name':show['theatre_name'],'screen_name':show['screen_name'],'seat_ids':ids,'seat_labels':', '.join(f"{s['row_label']}{s['seat_number']}" for s in picked),'total_amount':total,'status':'confirmed','payment_status':'succeeded','booked_at':demo_data.NOW}
  rows=session.get('demo_bookings',[]); rows.insert(0,booking); session['demo_bookings']=rows
  return redirect(url_for('main.confirmation',ref=booking['booking_ref']))
 if method not in ('demo_wallet','demo_cash','demo_card'): method='demo_wallet'
 db=connect(); cur=db.cursor()
 try:
  db.execute('BEGIN IMMEDIATE'); cur.execute("SELECT sh.show_id,sh.screen_id,sh.regular_price,sh.premium_price FROM shows sh WHERE sh.show_id=? AND sh.status='scheduled' AND sh.starts_at>datetime('now','localtime')",(show_id,)); show=cur.fetchone()
  if not show: raise ValueError('This show is no longer available.')
  marks=','.join(['?']*len(ids)); cur.execute(f'SELECT seat_id,seat_type FROM seats WHERE screen_id=? AND seat_id IN ({marks})',(show['screen_id'],*ids)); picked=cur.fetchall()
  if len(picked)!=len(ids): raise ValueError('One or more seats do not belong to this screen.')
  prices=[show['premium_price'] if s['seat_type']=='premium' else show['regular_price'] for s in picked]; total=sum(prices)
  import secrets
  ref=secrets.token_hex(6).upper(); cur.execute("INSERT INTO bookings(booking_ref,user_id,show_id,status,total_amount) VALUES(?,?,?,'pending',?)",(ref,session['user_id'],show_id,total)); bid=cur.lastrowid
  for s,p in zip(picked,prices): cur.execute('INSERT INTO booking_seats(booking_id,show_id,seat_id,unit_price) VALUES(?,?,?,?)',(bid,show_id,s['seat_id'],p))
  if failed:
   cur.execute("INSERT INTO payments(booking_id,method,amount,status,transaction_ref) VALUES(?,?,?,'failed',?)",(bid,method,total,'DEMO-'+ref)); cur.execute("UPDATE bookings SET status='failed' WHERE booking_id=?",(bid,)); cur.execute('DELETE FROM booking_seats WHERE booking_id=?',(bid,)); db.commit(); flash('Simulated payment failed. No seats were reserved; try again.','error'); return redirect(url_for('main.index'))
  cur.execute("INSERT INTO payments(booking_id,method,amount,status,transaction_ref) VALUES(?,?,?,'succeeded',?)",(bid,method,total,'DEMO-'+ref)); cur.execute("UPDATE bookings SET status='confirmed' WHERE booking_id=?",(bid,)); db.commit(); return redirect(url_for('main.confirmation',ref=ref))
 except Exception:
  db.rollback(); flash('Booking could not be completed. Seats may have just been booked; please choose again.','error'); return redirect(url_for('main.seats',show_id=show_id))
 finally: cur.close(); db.close()
@bp.get('/booking/<ref>')
def confirmation(ref):
 if not session.get('user_id'): return redirect(url_for('auth.login'))
 if current_app.config['DEMO_MODE']:
  booking=next((b for b in session.get('demo_bookings',[]) if b['booking_ref']==ref),None)
  if not booking: abort(404)
  return render_template('confirmation.html',booking=booking)
 db=connect(); cur=db.cursor(); cur.execute("SELECT b.*,m.title,sh.starts_at,t.name theatre_name,sc.name screen_name,GROUP_CONCAT(s.row_label || s.seat_number, ', ') seat_labels FROM bookings b JOIN shows sh ON b.show_id=sh.show_id JOIN movies m ON sh.movie_id=m.movie_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id JOIN booking_seats bs ON bs.booking_id=b.booking_id JOIN seats s ON s.seat_id=bs.seat_id WHERE b.booking_ref=? AND b.user_id=? GROUP BY b.booking_id",(ref,session['user_id'])); booking=cur.fetchone(); cur.close(); db.close()
 if not booking: abort(404)
 return render_template('confirmation.html',booking=booking)
@bp.get('/account/bookings')
def history():
 if not session.get('user_id'): return redirect(url_for('auth.login'))
 if current_app.config['DEMO_MODE']: return render_template('history.html',bookings=session.get('demo_bookings',[]))
 db=connect(); cur=db.cursor(); cur.execute("SELECT b.*,m.title,sh.starts_at,t.name theatre_name,GROUP_CONCAT(s.row_label || s.seat_number, ', ') seat_labels FROM bookings b JOIN shows sh ON b.show_id=sh.show_id JOIN movies m ON sh.movie_id=m.movie_id JOIN screens sc ON sh.screen_id=sc.screen_id JOIN theatres t ON sc.theatre_id=t.theatre_id LEFT JOIN booking_seats bs ON bs.booking_id=b.booking_id LEFT JOIN seats s ON s.seat_id=bs.seat_id WHERE b.user_id=? GROUP BY b.booking_id ORDER BY b.booked_at DESC",(session['user_id'],)); rows=cur.fetchall(); cur.close(); db.close(); return render_template('history.html',bookings=rows)
@bp.post('/booking/<ref>/cancel')
def cancel(ref):
 if not session.get('user_id'): return redirect(url_for('auth.login'))
 if current_app.config['DEMO_MODE']:
  rows=session.get('demo_bookings',[]); target=next((b for b in rows if b['booking_ref']==ref),None)
  if target and target['starts_at'].replace(tzinfo=None)>demo_data.NOW+timedelta(hours=2): target['status']='cancelled'; target['payment_status']='refunded'; session['demo_bookings']=rows; flash('Demo booking cancelled. Seats are available again.','success')
  else: flash('This demo booking is not eligible for cancellation.','error')
  return redirect(url_for('main.history'))
 db=connect(); cur=db.cursor()
 try:
  db.execute('BEGIN IMMEDIATE'); cur.execute("SELECT b.booking_id FROM bookings b JOIN shows sh ON b.show_id=sh.show_id WHERE b.booking_ref=? AND b.user_id=? AND b.status='confirmed' AND sh.starts_at>datetime('now','localtime','+2 hours')",(ref,session['user_id'])); booking=cur.fetchone()
  if booking:
   cur.execute("UPDATE bookings SET status='cancelled' WHERE booking_id=?",(booking['booking_id'],)); cur.execute("UPDATE payments SET status='refunded' WHERE booking_id=? AND status='succeeded'",(booking['booking_id'],)); cur.execute('DELETE FROM booking_seats WHERE booking_id=?',(booking['booking_id'],)); db.commit(); flash('Booking cancelled. Seats are available again.','success')
  else: db.rollback(); flash('This booking is not eligible for cancellation.','error')
 except Exception:
  db.rollback(); flash('Booking could not be cancelled. Please try again.','error')
 finally: cur.close(); db.close()
 return redirect(url_for('main.history'))


