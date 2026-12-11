import sqlite3
import requests
import time
import csv
import folium
from folium.plugins import HeatMap, MarkerCluster

DB = "ip_addresses.db"
DELAY = 1.4
LIMIT = 5000

def update_status(cur, ip, status, data=None):
    if status == "success":
        cur.execute("""
            UPDATE ip_addresses SET
                country=?, region=?, city=?, zip=?,
                latitude=?, longitude=?, isp=?, organization=?,
                as_number=?, timezone=?, lookup_status='success'
            WHERE ip=?
        """, (
            data.get("country", ""), data.get("regionName", ""),
            data.get("city", ""), data.get("zip", ""),
            data.get("lat"), data.get("lon"),
            data.get("isp", ""), data.get("org", ""),
            data.get("as", ""), data.get("timezone", ""),
            ip
        ))
    else:
        cur.execute("UPDATE ip_addresses SET lookup_status='failed' WHERE ip=?", (ip,))

def dashboard(cur):

    cur.execute("SELECT COUNT(*) FROM ip_addresses")
    total = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM ip_addresses
        WHERE lookup_status='success'
    """)
    success = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*)
        FROM ip_addresses
        WHERE lookup_status='failed'
    """)
    failed = cur.fetchone()[0]

    success_rate = (success / total * 100) if total else 0

    print("\n===== DASHBOARD =====")
    print(f"Total IPs: {total}")
    print(f"Successful Lookups: {success}")
    print(f"Failed Lookups: {failed}")
    print(f"Success Rate: {success_rate:.2f}%")

def top_countries(cur):

    print("\n===== TOP COUNTRIES =====")

    cur.execute("""
        SELECT country, COUNT(*) AS total
        FROM ip_addresses
        WHERE lookup_status='success'
        GROUP BY country
        ORDER BY total DESC
        LIMIT 10
    """)

    for country, total in cur.fetchall():
        print(f"{country}: {total}")

def search_ip(cur):

    ip = input("\nEnter an IP address: ")

    cur.execute("""
        SELECT ip, country, city, isp
        FROM ip_addresses
        WHERE ip = ?
    """, (ip,))

    result = cur.fetchone()

    if result:
        print("\nIP Information")
        print(f"IP: {result[0]}")
        print(f"Country: {result[1]}")
        print(f"City: {result[2]}")
        print(f"ISP: {result[3]}")
    else:
        print("IP not found.")

def export_csv(cur):

    cur.execute("""
        SELECT ip, country, city, isp
        FROM ip_addresses
    """)

    rows = cur.fetchall()

    with open("geolocation_report.csv", "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow(["IP", "Country", "City", "ISP"])

        writer.writerows(rows)

    print("\nReport exported to geolocation_report.csv")

def create_map(cur):

    cur.execute("""
        SELECT latitude, longitude, ip, city, region, country
        FROM ip_addresses
        WHERE latitude IS NOT NULL
        AND longitude IS NOT NULL
    """)

    all_rows = cur.fetchall()

    print(f"Total coordinates found: {len(all_rows)}")

    # Limit for testing
    marker_rows = all_rows[:1000]

    print(f"Displaying: {len(marker_rows)} locations")

    if not marker_rows:
        print("No coordinates found.")
        return

    world_map = folium.Map(
    location=[20, 0],
    zoom_start=2,
    tiles=(
        "https://server.arcgisonline.com/ArcGIS/rest/services/"
        "World_Street_Map/MapServer/tile/{z}/{y}/{x}"
    ),
    attr="Tiles &copy; Esri and its suppliers"
)
    # Marker Layer
    marker_cluster = MarkerCluster(
        name="IP Clusters"
    ).add_to(world_map)

    # Heat Layer Data
    heat_data = []

    for lat, lon, ip, city, region, country in marker_rows:

        heat_data.append([lat, lon])
        location_label = ", ".join(
            part for part in (city, region, country) if part
        ) or ip

        folium.Marker(
            location=[lat, lon],
            popup=(
                f"IP Address: {ip}<br>City: {city}"
                f"<br>State/Region: {region}<br>Country: {country}"
            ),
            tooltip=location_label
        ).add_to(marker_cluster)

    # Heat Map Layer
    HeatMap(
        heat_data,
        name="Heat Map"
    ).add_to(world_map)

    # Layer Toggle
    folium.LayerControl().add_to(world_map)

    world_map.save("ip_map.html")

    print("Combined map saved as ip_map.html")

def menu():

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    while True:

        print("\n===== IP GEOLOCATION SYSTEM =====")
        print("1. Dashboard")
        print("2. Top Countries")
        print("3. Search IP")
        print("4. Export CSV")
        print("5. Generate Map")
        print("6. Check Coordinates")
        print("7. Exit")

        choice = input("\nChoice: ")

        if choice == "1":
            dashboard(cur)

        elif choice == "2":
            top_countries(cur)

        elif choice == "3":
            search_ip(cur)

        elif choice == "4":
            export_csv(cur)

        elif choice == "5":
            create_map(cur)

        elif choice == "6":
            check_coordinates(cur)

        elif choice == "7":
            break

        else:
            print("Invalid option.")

    conn.close()

def check_coordinates(cur):

    cur.execute("""
        SELECT COUNT(*)
        FROM ip_addresses
        WHERE latitude IS NOT NULL
        AND longitude IS NOT NULL
    """)

    count = cur.fetchone()[0]

    print(f"\nIPs with coordinates: {count}")

def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    session = requests.Session()

    cur.execute("SELECT ip FROM ip_addresses WHERE lookup_status IS NULL LIMIT ?", (LIMIT,))
    ips = [row[0] for row in cur.fetchall()]

    total = len(ips)
    print(f"IP addresses waiting to be processed: {total}")

    if total == 0:
        print("\nAll IP addresses have already been processed. Database is up to date.")
        conn.close()
        return

    for i, ip in enumerate(ips, 1):
        print(f"\nProcessing {i}/{total} ({i/total*100:.1f}%) : {ip}")

        try:
            data = session.get(
                f"http://ip-api.com/json/{ip}?lang=en",
                timeout=10
            ).json()

            if data.get("status") == "fail" and data.get("message") == "rate limit":
                print("Rate limit reached. Stopping.")
                break

            if data.get("status") == "success":
                print(f"Location: {data.get('city','')}, {data.get('regionName','')}, {data.get('country','')}")
                update_status(cur, ip, "success", data)
            else:
                print(f"Lookup failed: {data.get('message','Unknown error')}")
                update_status(cur, ip, "failed")

            conn.commit()

        except Exception as e:
            print(f"Error processing {ip}: {e}")

        time.sleep(DELAY)

    conn.close()
    print("\n===================================")
    print("Geolocation processing completed.")
    print("===================================")

main()
menu()

