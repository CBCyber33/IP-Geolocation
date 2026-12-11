import sqlite3
import csv


DATABASE_FILE = "ip_addresses.db"
CSV_FILE = "ip_geolocation.csv"


# Connect to SQLite
connection = sqlite3.connect(DATABASE_FILE)

cursor = connection.cursor()


# Get successfully processed IP addresses
cursor.execute("""
SELECT
    ip,
    country,
    region,
    city,
    zip,
    latitude,
    longitude,
    isp,
    organization,
    as_number,
    timezone
FROM ip_addresses
WHERE lookup_status = 'success'
""")


rows = cursor.fetchall()


print(f"Records found in SQLite: {len(rows)}")


# CSV column names
fieldnames = [
    "IP",
    "Country",
    "Region",
    "City",
    "ZIP",
    "Latitude",
    "Longitude",
    "ISP",
    "Organization",
    "AS",
    "Timezone"
]


# Create CSV file
with open(
    CSV_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as csvfile:

    writer = csv.writer(csvfile)

    # Write header
    writer.writerow(fieldnames)

    # Write database records
    for row in rows:
        writer.writerow(row)


# Close database
connection.close()


print(f"CSV created: {CSV_FILE}")
print(f"Records written to CSV: {len(rows)}")                                                                                                                          