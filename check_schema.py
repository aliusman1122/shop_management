import sqlite3

conn = sqlite3.connect('shop_management.db')
c = conn.cursor()
c.execute("PRAGMA table_info(customers)")
print(c.fetchall())
