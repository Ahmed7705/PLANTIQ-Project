import pymysql

conn = pymysql.connect(host='localhost', user='root', password='')
cur = conn.cursor()
cur.execute("CREATE USER IF NOT EXISTS 'plantiq_user'@'localhost' IDENTIFIED BY 'plantiq_pass123'")
cur.execute("ALTER USER 'plantiq_user'@'localhost' IDENTIFIED BY 'plantiq_pass123'")
cur.execute("GRANT ALL PRIVILEGES ON plantiq_db.* TO 'plantiq_user'@'localhost'")
cur.execute("FLUSH PRIVILEGES")
print("User plantiq_user created and granted privileges!")
cur.close()
conn.close()

