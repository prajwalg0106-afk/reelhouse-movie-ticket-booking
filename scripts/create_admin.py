from getpass import getpass
from app import create_app
from database.db import connect
from werkzeug.security import generate_password_hash
app=create_app()
with app.app_context():
 name=input('Admin full name: ').strip(); email=input('Admin email: ').strip().lower(); password=getpass('Admin password (12+ characters): ')
 if len(password)<12: raise SystemExit('Use at least 12 characters.')
 db=connect(); cur=db.cursor()
 try:
  cur.execute("INSERT INTO users(full_name,email,phone,password_hash,role) VALUES(?,?,?,?,'admin')",(name,email,'N/A',generate_password_hash(password))); db.commit(); print('Administrator created.')
 except Exception as e: db.rollback(); raise SystemExit(f'Could not create administrator: {e}')
 finally: cur.close(); db.close()
