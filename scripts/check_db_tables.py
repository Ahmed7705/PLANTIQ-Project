# -*- coding: utf-8 -*-
import sys
import os
sys.path.append(os.path.abspath('.'))

from backend.db import get_db_connection

conn = get_db_connection()
cur = conn.cursor()
cur.execute("SHOW TABLES")
tables = [list(r.values())[0] for r in cur.fetchall()]
print("Tables in database:")
for t in tables:
    cur.execute(f"SELECT COUNT(*) as cnt FROM `{t}`")
    cnt = cur.fetchone()['cnt']
    print(f" - {t}: {cnt} rows")

conn.close()
