#!/usr/bin/env python3
"""
PLANTIQ safe schema bootstrap and SQL migration runner.

- Reads database/schema.sql but removes its DROP TABLE statements.
- Converts CREATE TABLE statements to CREATE TABLE IF NOT EXISTS.
- Applies one-time SQL files in database/migrations/ in filename order.
- Never inserts demo users or demo records.
- Never attempts a root/blank-password fallback.

Run locally after setting DB_* values in the ignored project .env file:
    python database/migrate.py
"""

import os
import re
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from pymysql.cursors import DictCursor

ROOT = Path(__file__).resolve().parents[1]
DATABASE_DIR = ROOT / "database"
SCHEMA_FILE = DATABASE_DIR / "schema.sql"
MIGRATIONS_DIR = DATABASE_DIR / "migrations"

load_dotenv(ROOT / ".env")


def database_config():
    config = {
        "host": os.getenv("DB_HOST", "").strip(),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "").strip(),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "").strip(),
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": False,
        "connect_timeout": int(os.getenv("DB_CONNECT_TIMEOUT", "10")),
        "read_timeout": int(os.getenv("DB_READ_TIMEOUT", "30")),
        "write_timeout": int(os.getenv("DB_WRITE_TIMEOUT", "30")),
    }
    missing = [
        key for key in ("host", "user", "password", "database")
        if not config[key]
    ]
    if missing:
        raise RuntimeError(
            "Missing required .env values: " + ", ".join(
                {"host": "DB_HOST", "user": "DB_USER",
                 "password": "DB_PASSWORD", "database": "DB_NAME"}[key]
                for key in missing
            )
        )
    return config


def clean_sql_script(sql_text, safe_baseline=False):
    """Remove full-line SQL comments and split a simple DDL script safely."""
    sql_text = sql_text.replace("\ufeff", "")
    sql_text = re.sub(r"(?m)^\s*--.*$", "", sql_text)

    if safe_baseline:
        # The repository's original schema.sql begins by dropping all tables.
        # Remove those statements so this runner cannot erase production data.
        sql_text = re.sub(
            r"(?im)^\s*DROP\s+TABLE\s+IF\s+EXISTS\s+[^;]+;\s*",
            "",
            sql_text,
        )
        sql_text = re.sub(
            r"(?im)^\s*SET\s+FOREIGN_KEY_CHECKS\s*=\s*[01]\s*;\s*",
            "",
            sql_text,
        )
        sql_text = re.sub(
            r"(?im)\bCREATE\s+TABLE\s+(?!IF\s+NOT\s+EXISTS)",
            "CREATE TABLE IF NOT EXISTS ",
            sql_text,
        )

    return [statement.strip() for statement in sql_text.split(";")
            if statement.strip()]


def apply_baseline(cursor):
    if not SCHEMA_FILE.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_FILE}")

    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    statements = clean_sql_script(schema, safe_baseline=True)
    for statement in statements:
        cursor.execute(statement)
    print(f"[OK] Baseline schema checked ({len(statements)} SQL statements).")


def apply_versioned_migrations(connection, cursor):
    MIGRATIONS_DIR.mkdir(parents=True, exist_ok=True)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS plantiq_schema_migrations (
            version VARCHAR(191) NOT NULL PRIMARY KEY,
            applied_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """
    )
    connection.commit()

    migration_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    for migration_file in migration_files:
        version = migration_file.name
        cursor.execute(
            "SELECT version FROM plantiq_schema_migrations WHERE version = %s",
            (version,),
        )
        if cursor.fetchone():
            print(f"[SKIP] Already applied: {version}")
            continue

        statements = clean_sql_script(
            migration_file.read_text(encoding="utf-8")
        )
        try:
            for statement in statements:
                cursor.execute(statement)
            cursor.execute(
                "INSERT INTO plantiq_schema_migrations (version) VALUES (%s)",
                (version,),
            )
            connection.commit()
            print(f"[OK] Applied migration: {version}")
        except Exception:
            connection.rollback()
            raise


def main():
    try:
        config = database_config()
        print("Connecting to the configured PLANTIQ database...")
        connection = pymysql.connect(**config)
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT VERSION() AS server_version")
                version_row = cursor.fetchone()
                print(f"[OK] Connected. Database server: {version_row['server_version']}")

                apply_baseline(cursor)
                connection.commit()
                apply_versioned_migrations(connection, cursor)

                cursor.execute("SHOW TABLES")
                table_rows = cursor.fetchall()
                table_names = [next(iter(row.values())) for row in table_rows]
                app_tables = [
                    name for name in table_names
                    if name != "plantiq_schema_migrations"
                ]
                print(f"[OK] Application tables present: {len(app_tables)}")
                for table_name in app_tables:
                    print(f" - {table_name}")
        finally:
            connection.close()

        print("[DONE] PLANTIQ schema is ready. No demo data was inserted.")
    except Exception as exc:
        print(f"[ERROR] Migration failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
