import pymysql

conn = pymysql.connect(host='localhost', user='root', password='')
cur = conn.cursor()
try:
    cur.execute("REPAIR TABLE mysql.db")
    print("Repaired mysql.db:", cur.fetchall())
except Exception as e:
    print("Error repairing mysql.db:", e)

try:
    cur.execute("REPAIR TABLE mysql.user")
    print("Repaired mysql.user:", cur.fetchall())
except Exception as e:
    print("Error repairing mysql.user:", e)

try:
    cur.execute("FLUSH PRIVILEGES")
    print("Flushed privileges")
except Exception as e:
    print("Error flushing:", e)

cur.close()
conn.close()

