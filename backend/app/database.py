import sqlite3
from contextlib import closing
from .config import settings
from .models_db import schema


def connect():
    db = sqlite3.connect(settings["DATABASE_URL"].removeprefix("sqlite:///"))
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize():
    with closing(connect()) as db:
        db.executescript(schema)


def query(sql, *values):
    with closing(connect()) as db:
        return [dict(r) for r in db.execute(sql, values)]


def save(sql, *values):
    # One short transaction per write keeps network waits outside database locks.
    with closing(connect()) as db, db:
        return db.execute(sql, values).lastrowid


def insert(table, record):
    # Table and column names come only from internal code and validated schemas.
    return save(
        f"INSERT INTO {table} ({','.join(record)}) VALUES ({','.join('?' for _ in record)})",
        *record.values(),
    )
