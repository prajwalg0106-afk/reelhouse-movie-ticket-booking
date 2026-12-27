from urllib.parse import urlsplit
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import connect
bp=Blueprint('auth',__name__)
def safe_next(value):
 parsed=urlsplit(value or '')
 return value if value and not parsed.netloc and not parsed.scheme and value.startswith('/') else None
@bp.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  name=request.form.get('full_name','').strip(); email=request.form.get('email','').strip().lower(); phone=request.form.get('phone','').strip(); pw=request.form.get('password',''); confirm=request.form.get('confirm_password','')
  if not name or len(name)>120 or '@' not in email or not phone or len(pw)<8 or pw!=confirm: flash('Check your details. Passwords must match and contain at least 8 characters.','error'); return render_template('register.html',next_url=safe_next(request.form.get('next')))
  if current_app.config['DEMO_MODE']:
   session.clear(); session['user_id']=-1; session['name']=name; session['role']='customer'; session['demo_bookings']=[]; flash('Demo profile ready. It is stored only for this browser session.','success'); return redirect(url_for('main.index'))
  db=connect(); cur=db.cursor()
  try:
   cur.execute('INSERT INTO users(full_name,email,phone,password_hash) VALUES(?,?,?,?)',(name,email,phone,generate_password_hash(pw))); db.commit(); flash('Account created. Please sign in.','success'); return redirect(url_for('auth.login',next=safe_next(request.form.get('next'))))
  except Exception: db.rollback(); flash('That email may already be registered.','error')
  finally: cur.close(); db.close()
 return render_template('register.html',next_url=safe_next(request.args.get('next')))
@bp.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  if current_app.config['DEMO_MODE']:
   session.clear(); session['user_id']=-1; session['name']='Demo Customer'; session['role']='customer'; session['demo_bookings']=[]; flash('Signed in to temporary demo mode.','success'); return redirect(url_for('main.index'))
  db=connect(); cur=db.cursor(); cur.execute('SELECT user_id,full_name,email,password_hash,role FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)); u=cur.fetchone(); cur.close(); db.close()
  if u and check_password_hash(u['password_hash'],request.form.get('password','')):
   session.clear(); session['user_id']=u['user_id']; session['name']=u['full_name']; session['role']=u['role']; return redirect(safe_next(request.form.get('next')) or (url_for('admin.dashboard') if u['role']=='admin' else url_for('main.index')))
  flash('Email or password was not recognized.','error')
 return render_template('login.html',next_url=safe_next(request.args.get('next')))
@bp.route('/logout')
def logout(): session.clear(); return redirect(url_for('main.index'))
