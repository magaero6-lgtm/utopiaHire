import sqlite3

conn = sqlite3.connect('utopiahire.db')
cursor = conn.cursor()
cursor.execute("SELECT id, email FROM users;")
users = cursor.fetchall()
print(f"Users in database: {len(users)}")
for user in users:
    print(f"  - ID: {user[0]}, Email: {user[1]}")
conn.close()
