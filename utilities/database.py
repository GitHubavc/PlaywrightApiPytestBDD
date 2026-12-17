import sqlite3
from contextlib import contextmanager


@contextmanager
def connect(path):
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        with db:  # Commit on success, roll back on error.
            yield db
    finally:
        db.close()


def find_order(path, order_id):
    with connect(path) as db:
        row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
        return dict(row) if row else None


def order_count(path):
    with connect(path) as db:
        return db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
