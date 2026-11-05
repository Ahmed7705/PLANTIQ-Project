import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config


def get_db_connection():
    """Open a MySQL/MariaDB connection using environment-based settings."""
    options = {
        "host": Config.DB_HOST,
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "database": Config.DB_NAME,
        "port": Config.DB_PORT,
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": True,
        "connect_timeout": Config.DB_CONNECT_TIMEOUT,
        "read_timeout": Config.DB_READ_TIMEOUT,
        "write_timeout": Config.DB_WRITE_TIMEOUT,
    }

    # Supply a CA file only when the database provider gives you one.
    if Config.DB_SSL_CA:
        options["ssl"] = {"ca": Config.DB_SSL_CA}

    if Config.DB_HOST not in ('localhost', '127.0.0.1') and not Config.DB_PASSWORD:
        raise RuntimeError(
            "DB_PASSWORD is not configured. Add it as an encrypted "
            "environment variable before calling the database."
        )

    return pymysql.connect(**options)


def query_db(query, args=(), one=False):
    """Execute a SELECT query and return all rows or the first row."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            rows = cursor.fetchall()
            return (rows[0] if rows else None) if one else rows
    finally:
        conn.close()


def execute_db(query, args=()):
    """Execute an INSERT, UPDATE, or DELETE statement."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            return cursor.lastrowid, cursor.rowcount
    finally:
        conn.close()
