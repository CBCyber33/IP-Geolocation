import sqlite3

print("Starting...")

conn = sqlite3.connect("ip_addresses.db")
print("Database opened")

cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM ip_addresses")

result = cursor.fetchone()

print("Result:", result)

conn.close()

print("Finished")
