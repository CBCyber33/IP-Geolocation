import csv
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "ip_addresses.db"
CSV_FILE = BASE_DIR / "ip_geolocation.csv"
MAP_FILE = BASE_DIR / "ip_geolocation_map.html"


def connect_database():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def dashboard():
    with connect_database() as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM ip_addresses"
        ).fetchone()[0]
        success = connection.execute(
            "SELECT COUNT(*) FROM ip_addresses WHERE lookup_status = 'success'"
        ).fetchone()[0]
        failed = connection.execute(
            "SELECT COUNT(*) FROM ip_addresses WHERE lookup_status = 'failed'"
        ).fetchone()[0]
        pending = total - success - failed
        countries = connection.execute(
            """
            SELECT COUNT(DISTINCT country)
            FROM ip_addresses
            WHERE lookup_status = 'success'
              AND country IS NOT NULL
              AND country <> ''
            """
        ).fetchone()[0]

    print("\nIP Geolocation Dashboard")
    print("=" * 28)
    print(f"Total IP addresses: {total}")
    print(f"Successful lookups: {success}")
    print(f"Failed lookups:     {failed}")
    print(f"Pending lookups:    {pending}")
    print(f"Countries found:    {countries}")


def top_countries(limit=10):
    with connect_database() as connection:
        rows = connection.execute(
            """
            SELECT country, COUNT(*) AS ip_count
            FROM ip_addresses
            WHERE lookup_status = 'success'
              AND country IS NOT NULL
              AND country <> ''
            GROUP BY country
            ORDER BY ip_count DESC, country ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    print("\nTop Countries")
    print("-" * 36)
    if not rows:
        print("No successful geolocation results.")
        return

    for rank, row in enumerate(rows, 1):
        print(f"{rank:>2}. {row['country']:<25} {row['ip_count']}")


def search_by_ip():
    ip = input("\nEnter IP address: ").strip()
    if not ip:
        print("No IP address entered.")
        return

    with connect_database() as connection:
        row = connection.execute(
            "SELECT * FROM ip_addresses WHERE ip = ?",
            (ip,),
        ).fetchone()

    if row is None:
        print(f"No record found for {ip}.")
        return

    fields = [
        "ip",
        "country",
        "region",
        "city",
        "zip",
        "latitude",
        "longitude",
        "isp",
        "organization",
        "as_number",
        "timezone",
        "lookup_status",
    ]
    print("\nIP Address Details")
    print("-" * 36)
    for field in fields:
        print(f"{field.replace('_', ' ').title():<16}: {row[field] or '-'}")


def export_to_csv():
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
        "Timezone",
    ]
    columns = [
        "ip",
        "country",
        "region",
        "city",
        "zip",
        "latitude",
        "longitude",
        "isp",
        "organization",
        "as_number",
        "timezone",
    ]

    with connect_database() as connection:
        rows = connection.execute(
            f"""
            SELECT {", ".join(columns)}
            FROM ip_addresses
            WHERE lookup_status = 'success'
            """
        ).fetchall()

    with CSV_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(fieldnames)
        writer.writerows([tuple(row[column] for column in columns) for row in rows])

    print(f"\nCSV created: {CSV_FILE}")
    print(f"Records written: {len(rows)}")


def create_interactive_map():
    try:
        import folium
        from folium.plugins import HeatMap, MarkerCluster
    except ImportError:
        print("\nFolium is not installed. Install it with: pip install folium")
        return

    with connect_database() as connection:
        rows = connection.execute(
            """
            SELECT ip, country, region, city, zip, latitude, longitude,
                   isp, organization, as_number, timezone
            FROM ip_addresses
            WHERE lookup_status = 'success'
              AND latitude IS NOT NULL
              AND longitude IS NOT NULL
            """
        ).fetchall()

    map_object = folium.Map(location=[20, 0], zoom_start=2)

    heat_layer = folium.FeatureGroup(name="IP Heat Map")
    HeatMap(
        [[row["latitude"], row["longitude"]] for row in rows],
        radius=15,
        blur=20,
        min_opacity=0.3,
    ).add_to(heat_layer)
    heat_layer.add_to(map_object)

    cluster_layer = folium.FeatureGroup(name="IP Marker Clusters")
    cluster = MarkerCluster().add_to(cluster_layer)
    for row in rows:
        popup = (
            f"<b>IP:</b> {row['ip']}<br>"
            f"<b>City:</b> {row['city'] or '-'}<br>"
            f"<b>Region:</b> {row['region'] or '-'}<br>"
            f"<b>Country:</b> {row['country'] or '-'}<br>"
            f"<b>ZIP:</b> {row['zip'] or '-'}<br>"
            f"<b>ISP:</b> {row['isp'] or '-'}<br>"
            f"<b>Organization:</b> {row['organization'] or '-'}<br>"
            f"<b>AS:</b> {row['as_number'] or '-'}<br>"
            f"<b>Timezone:</b> {row['timezone'] or '-'}"
        )
        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=folium.Popup(popup, max_width=350),
            tooltip=row["ip"],
        ).add_to(cluster)
    cluster_layer.add_to(map_object)

    folium.LayerControl().add_to(map_object)
    if rows:
        map_object.fit_bounds(
            [[row["latitude"], row["longitude"]] for row in rows]
        )

    map_object.save(str(MAP_FILE))
    print(f"\nMap created: {MAP_FILE}")
    print(f"Locations plotted: {len(rows)}")


def print_menu():
    print("\nIP Geolocation Application")
    print("=" * 28)
    print("1. Dashboard summary")
    print("2. Top countries report")
    print("3. Search by IP")
    print("4. Export to CSV")
    print("5. Create interactive map")
    print("0. Exit")


def main():
    if not DATABASE_FILE.exists():
        print(f"Database not found: {DATABASE_FILE}")
        print("Run ip_database.py first to create it.")
        return

    while True:
        print_menu()
        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            dashboard()
        elif choice == "2":
            top_countries()
        elif choice == "3":
            search_by_ip()
        elif choice == "4":
            export_to_csv()
        elif choice == "5":
            create_interactive_map()
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Invalid option. Choose a number from 0 to 5.")


if __name__ == "__main__":
    main()
