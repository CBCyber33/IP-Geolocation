# IP Geolocation

The IP Geolocation Analysis System is a Python application that processes IP addresses, prevents duplicate records, and retrieves geographic information using a geolocation API. It stores the results in SQLite and provides interactive dashboards, geographic analysis, CSV reports, and map visualizations.

## Features

- SQLite database storage
- Duplicate IP address prevention
- Automated IP geolocation lookup
- Interactive statistics dashboard
- Top countries analysis
- IP address search
- CSV report export
- Interactive map with marker clusters and heatmap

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


## Project Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Top Countries
![Top Countries](screenshots/top_countries.png)

### Interactive Map
![Interactive Map](screenshots/ip_   

The scripts generate local SQLite, CSV, and HTML files. These generated files
are excluded from Git so IP addresses and geolocation data are not committed.

