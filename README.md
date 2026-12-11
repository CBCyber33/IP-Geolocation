# IP Geolocation

A collection of Python scripts for loading IP addresses into SQLite, retrieving
geolocation data, exporting successful lookups, and creating Folium maps.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

1. Put a whitespace-separated list of IP addresses in `badipsexperiment.txt`.
2. Run `python ip_database.py` to create `ip_addresses.db`.
3. Run `python geolocate_database.py` to geolocate pending addresses.
4. Run `python ip_geolocation_app.py` for the interactive dashboard.
5. Optionally run `python export_to_csv.py` or `python create_ip_map.py`.

The scripts generate local SQLite, CSV, and HTML files. These generated files
are excluded from Git so IP addresses and geolocation data are not committed.
*** Add File: C:\Users\ririb\Desktop\IP Geolocation\requirements.txt
folium
requests
