from app import create_app
from database.db import connect

app = create_app()
with app.app_context():
    db = connect()
    try:
        print(f"SQLite database: {app.config['DATABASE_PATH']}")
        for table in ('users', 'movies', 'theatres', 'screens', 'seats', 'shows', 'bookings'):
            count = db.execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0]
            print(f'{table.title()}: {count}')
    finally:
        db.close()
