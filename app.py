import os
from flask import Flask,render_template
from flask_wtf.csrf import CSRFProtect, CSRFError
from config import Config
from routes.auth import bp as auth_bp
from routes.main import bp as main_bp
from routes.admin import bp as admin_bp
from database.db import init_db

def create_app():
 app=Flask(__name__); app.config.from_object(Config); CSRFProtect(app); app.register_blueprint(auth_bp); app.register_blueprint(main_bp); app.register_blueprint(admin_bp)
 if not app.config['DEMO_MODE']:
  init_db(app)
 @app.errorhandler(CSRFError)
 def csrf_error(e): return render_template('error.html',code=400,message='This form expired. Refresh the page and try again.'),400
 @app.errorhandler(403)
 def forbidden(e): return render_template('error.html',code=403,message='Administrator access required.'),403
 @app.errorhandler(404)
 def missing(e): return render_template('error.html',code=404,message='That page could not be found.'),404
 @app.errorhandler(Exception)
 def failed(e):
  if app.testing: raise e
  app.logger.exception('Unhandled request error'); return render_template('error.html',code=500,message='Something went wrong. Check the app log and database connection.'),500
 return app
app=create_app()
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.getenv('PORT','5000')),debug=False)

