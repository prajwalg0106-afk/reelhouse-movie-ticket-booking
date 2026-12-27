import os
from dotenv import load_dotenv
load_dotenv()
def env_bool(name,default=False): return os.getenv(name,str(default)).strip().lower() in ('1','true','yes','on')
class Config:
 SECRET_KEY=os.getenv('FLASK_SECRET_KEY','local-demo-key-change-before-deployment')
 DATABASE_PATH=os.getenv('DATABASE_PATH',os.path.join(os.path.dirname(__file__),'instance','reelhouse.sqlite3'))
 DEMO_MODE=env_bool('DEMO_MODE',False)
 SESSION_COOKIE_HTTPONLY=True
 SESSION_COOKIE_SAMESITE='Lax'
 SESSION_COOKIE_SECURE=env_bool('SESSION_COOKIE_SECURE',False)
