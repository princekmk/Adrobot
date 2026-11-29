import sqlite3

connection = sqlite3.connect("adrobot.db")
cursor = connection.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

print("Таблицы в базе данных:")
for table in cursor.fetchall():
    print("-", table[0])

connection.close()
