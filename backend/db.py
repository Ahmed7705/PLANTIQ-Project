import threading
import pymysql
from pymysql.cursors import DictCursor
from backend.config import Config

_CONN_LOCK = threading.RLock()
_PERSISTENT_CONN = None
_USER_COLS_CHECKED = False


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

    if Config.DB_SSL_CA:
        options["ssl"] = {"ca": Config.DB_SSL_CA}

    if Config.DB_HOST not in ('localhost', '127.0.0.1') and not Config.DB_PASSWORD:
        raise RuntimeError(
            "DB_PASSWORD is not configured. Add it as an encrypted "
            "environment variable before calling the database."
        )

    return pymysql.connect(**options)


def _get_reusable_connection():
    """
    Maintain one persistent connection per worker process (thread-safe via _CONN_LOCK)
    so Vercel serverless containers reuse the socket across requests instead of
    exhausting Hostinger's max_connections_per_hour (500/hr) limit.
    """
    global _PERSISTENT_CONN
    if _PERSISTENT_CONN is not None:
        try:
            _PERSISTENT_CONN.ping(reconnect=True)
            return _PERSISTENT_CONN
        except Exception:
            try:
                _PERSISTENT_CONN.close()
            except Exception:
                pass
            _PERSISTENT_CONN = None

    _PERSISTENT_CONN = get_db_connection()
    return _PERSISTENT_CONN


def ensure_extended_user_columns():
    """Lazily ensure user & device pairing schema extensions exist once per process (0 extra connections)."""
    global _USER_COLS_CHECKED
    if _USER_COLS_CHECKED:
        return
    with _CONN_LOCK:
        if _USER_COLS_CHECKED:
            return
        conn = _get_reusable_connection()
        with conn.cursor() as cursor:
            cursor.execute("SHOW COLUMNS FROM users")
            cols = {row["Field"] for row in cursor.fetchall()}
            if "university_id" not in cols:
                cursor.execute("ALTER TABLE users ADD COLUMN university_id VARCHAR(20) NULL AFTER username")
            if "job_title" not in cols:
                cursor.execute("ALTER TABLE users ADD COLUMN job_title VARCHAR(100) NULL AFTER role")

            cursor.execute("SHOW COLUMNS FROM devices")
            dcols = {row["Field"] for row in cursor.fetchall()}
            if "pairing_password_hash" not in dcols:
                cursor.execute("ALTER TABLE devices ADD COLUMN pairing_password_hash VARCHAR(255) NULL AFTER firmware_version")
            if "qr_pairing_code" not in dcols:
                cursor.execute("ALTER TABLE devices ADD COLUMN qr_pairing_code VARCHAR(120) NULL AFTER pairing_password_hash")

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_devices (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    device_id VARCHAR(50) NOT NULL,
                    paired_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY uq_user_device (user_id, device_id),
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        _USER_COLS_CHECKED = True


def close_db_connection(exception=None):
    """Keep persistent connection open across requests; discard only on broken transport."""
    global _PERSISTENT_CONN
    if exception is not None and isinstance(exception, pymysql.MySQLError):
        with _CONN_LOCK:
            if _PERSISTENT_CONN is not None:
                try:
                    _PERSISTENT_CONN.close()
                except Exception:
                    pass
                _PERSISTENT_CONN = None


def query_db(query, args=(), one=False):
    """Execute a SELECT query on the reusable worker connection."""
    with _CONN_LOCK:
        conn = _get_reusable_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, args)
                rows = cursor.fetchall()
                return (rows[0] if rows else None) if one else rows
        except pymysql.OperationalError:
            # Reconnect once if idle socket dropped
            global _PERSISTENT_CONN
            _PERSISTENT_CONN = None
            conn = _get_reusable_connection()
            with conn.cursor() as cursor:
                cursor.execute(query, args)
                rows = cursor.fetchall()
                return (rows[0] if rows else None) if one else rows


def execute_db(query, args=()):
    """Execute an INSERT, UPDATE, or DELETE statement on the reusable worker connection."""
    with _CONN_LOCK:
        conn = _get_reusable_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(query, args)
                return cursor.lastrowid, cursor.rowcount
        except pymysql.OperationalError:
            global _PERSISTENT_CONN
            _PERSISTENT_CONN = None
            conn = _get_reusable_connection()
            with conn.cursor() as cursor:
                cursor.execute(query, args)
                return cursor.lastrowid, cursor.rowcount
