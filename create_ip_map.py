import sqlite3
import folium
from folium.plugins import MarkerCluster, HeatMap


DATABASE_FILE = "ip_addresses.db"
MAP_FILE = "ip_geolocation_map.html"


connection = sqlite3.connect(DATABASE_FILE)
connection.row_factory = sqlite3.Row
rows = connection.execute("""
    SELECT
        ip AS IP,
        country AS Country,
        region AS Region,
        city AS City,
        zip AS ZIP,
        latitude AS Latitude,
        longitude AS Longitude,
        isp AS ISP,
        organization AS Organization,
        as_number AS "AS",
        timezone AS Timezone
    FROM ip_addresses
    WHERE lookup_status = 'success'
      AND latitude IS NOT NULL
      AND longitude IS NOT NULL
""").fetchall()
connection.close()

results = [dict(row) for row in rows]


print(f"Locations loaded from database: {len(results)}")


# ============================================================
# STEP 2: CREATE MAP
# ============================================================

m = folium.Map(
    location=[20, 0],
    zoom_start=2
)


# ============================================================
# STEP 3: CREATE HEAT MAP
# ============================================================

heat_layer = folium.FeatureGroup(
    name="IP Heat Map"
)


heat_data = []


for row in results:

    heat_data.append([
        row["Latitude"],
        row["Longitude"]
    ])


HeatMap(
    heat_data,
    radius=15,
    blur=20,
    min_opacity=0.3
).add_to(heat_layer)


heat_layer.add_to(m)


# ============================================================
# STEP 4: CREATE MARKER CLUSTER
# ============================================================

cluster_layer = folium.FeatureGroup(
    name="IP Marker Clusters"
)


cluster = MarkerCluster().add_to(
    cluster_layer
)


for row in results:

    popup = f"""
    <b>IP:</b> {row['IP']}<br>
    <b>City:</b> {row['City']}<br>
    <b>Region:</b> {row['Region']}<br>
    <b>Country:</b> {row['Country']}<br>
    <b>ZIP:</b> {row['ZIP']}<br>
    <b>ISP:</b> {row['ISP']}<br>
    <b>Organization:</b> {row['Organization']}<br>
    <b>AS:</b> {row['AS']}<br>
    <b>Timezone:</b> {row['Timezone']}
    """


    folium.Marker(
        location=[
            row["Latitude"],
            row["Longitude"]
        ],

        popup=folium.Popup(
            popup,
            max_width=350
        ),

        tooltip=row["IP"]

    ).add_to(cluster)


cluster_layer.add_to(m)


# ============================================================
# STEP 5: ADD LAYER CONTROL
# ============================================================

folium.LayerControl().add_to(m)


# ============================================================
# STEP 6: FIT MAP TO DATA
# ============================================================

if results:

    bounds = [
        [
            row["Latitude"],
            row["Longitude"]
        ]

        for row in results
    ]

    m.fit_bounds(bounds)


# ============================================================
# STEP 7: SAVE MAP
# ============================================================

m.save(MAP_FILE)


print(f"Map created: {MAP_FILE}")