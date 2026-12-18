import sqlite3
from pathlib import Path

DB = "ip_addresses.db"

# Ask the user for their IP address file
INPUT_FILE = input("Enter your IP address filename: ").strip()

# Check whether the file exists
if not Path(INPUT_FILE).is_file():
    print("File not found. Please check the filename.")
    raise SystemExit

# Fields to add if missing
EXTRA_COLUMNS = {
    "country": "TEXT", "region": "TEXT", "city": "TEXT", "zip": "TEXT",
    "latitude": "REAL", "longitude": "REAL", "isp": "TEXT",
    "organization": "TEXT", "as_number": "TEXT", "timezone": "TEXT",
    "lookup_status": "TEXT"
}

def ensure_columns(cursor):
    existing = {row[1] for row in cursor.execute("PRAGMA table_info(ip_addresses)")}
    for col, dtype in EXTRA_COLUMNS.items():
        if col not in existing:
            cursor.execute(f"ALTER TABLE ip_addresses ADD COLUMN {col} {dtype}")

def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # Create table if missing
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ip_addresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT UNIQUE NOT NULL
        )
    """)

    ensure_columns(cur)

    # Remove duplicate IP rows (old databases)
    cur.execute("""
        DELETE FROM ip_addresses
        WHERE rowid NOT IN (
            SELECT MIN(rowid) FROM ip_addresses GROUP BY ip
        )
    """)

    # Ensure unique index
    cur.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_ip_addresses_ip
        ON ip_addresses (ip)
    """)

    # Read IPs from file
    with open(INPUT_FILE, "r") as f:
        ips = list(dict.fromkeys(f.read().split()))

    print(f"Unique IP addresses found in text file: {len(ips)}")

    # Insert IPs (ignore duplicates)
    cur.executemany(
        "INSERT OR IGNORE INTO ip_addresses (ip) VALUES (?)",
        [(ip,) for ip in ips]
    )

    conn.commit()

    # Count stored IPs
    cur.execute("SELECT COUNT(*) FROM ip_addresses")
    print(f"Unique IP addresses in database: {cur.fetchone()[0]}")

    conn.close()
    print(f"Database created: {DB}")

main()
