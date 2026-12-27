import sqlite3
from datetime import date, datetime
from pathlib import Path

from flask import current_app


def _adapt_datetime(value):
    return value.isoformat(sep=' ')


sqlite3.register_adapter(datetime, _adapt_datetime)
sqlite3.register_adapter(date, date.isoformat)
sqlite3.register_converter('DATE', lambda value: date.fromisoformat(value.decode()))
sqlite3.register_converter('DATETIME', lambda value: datetime.fromisoformat(value.decode()))
sqlite3.register_converter('TIMESTAMP', lambda value: datetime.fromisoformat(value.decode()))


def connect():
    path = Path(current_app.config['DATABASE_PATH'])
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db


def init_db(app):
    from database.seed import seed_database

    path = Path(app.config['DATABASE_PATH'])
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, detect_types=sqlite3.PARSE_DECLTYPES)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    db.execute('PRAGMA journal_mode = WAL')
    try:
        schema_path = Path(__file__).resolve().parent.parent / 'schema.sql'
        db.executescript(schema_path.read_text(encoding='utf-8'))
        seed_database(db)
        db.commit()
    finally:
        db.close()
