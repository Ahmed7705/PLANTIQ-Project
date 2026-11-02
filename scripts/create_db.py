import pymysql

conn = pymysql.connect(host='localhost', user='root', password='')
cur = conn.cursor()
cur.execute("CREATE DATABASE IF NOT EXISTS plantiq_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
print("Ensured plantiq_db exists!")
cur.close()
conn.close()

