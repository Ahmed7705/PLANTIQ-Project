import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config

def get_db_connection():
    """Returns a new connection to MariaDB/MySQL plantiq_db with DictCursor."""
    return pymysql.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        port=Config.DB_PORT,
        charset='utf8mb4',
        cursorclass=DictCursor,
        autocommit=True
    )

def query_db(query, args=(), one=False):
    """Executes a SELECT query and returns all or single row."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            rv = cursor.fetchall()
            return (rv[0] if rv else None) if one else rv
    finally:
        conn.close()

def execute_db(query, args=()):
    """Executes an INSERT, UPDATE, or DELETE query and returns lastrowid and affected rows."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(query, args)
            last_id = cursor.lastrowid
            affected = cursor.rowcount
            return last_id, affected
    finally:
        conn.close()
