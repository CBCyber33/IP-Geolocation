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

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Main programming language used to develop the application |
| SQLite | Stores and manages IP address and geolocation data |
| Requests | Communicates with the geolocation API |
| IP-API | Retrieves geographic and network information |
| Folium | Creates interactive maps with marker clusters and heatmaps |
| CSV | Exports geolocation results into reports |
| Git & GitHub | Tracks code changes and hosts the project repository |

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Usage

This project allows users to analyze IP addresses using
Python, SQLite, and a geolocation API.

### Running the Application

1. Create a text file containing the IP addresses you want to analyze.
2. Run `python ip_database.py` and enter the filename when prompted.
3. Run `geolocate_database.py` to retrieve geographic data.
4. Run `ip_geolocation_app.py` to access the interactive dashboard.
5. Use the menu to view statistics, search IP addresses,
   export reports, and generate interactive maps.


## Project Screenshots

### 1. Dashboard Overview

Displays the total IP addresses, successful lookups,
failed lookups, and overall success rate.

![Dashboard Overview](screenshots/dashboard.png)

### 2. Top Countries Analysis

Displays the countries most frequently associated
with the collected IP addresses.

![Top Countries Analysis](screenshots/top_countries.png)

### 3. Interactive Geolocation Map

Visualizes geographic distribution using marker
clusters and heatmap layers.

![Interactive Geolocation Map](screenshots/ip_map.png)

## Data Privacy

The application generates local SQLite databases, CSV reports, and HTML maps. These files are excluded from Git to prevent collected IP addresses and geolocation data from being uploaded to the repository.

## Project Limitations

- IP geolocation results are approximate and may not reflect a device's actual location.
- VPNs and proxy servers can affect geographic accuracy.
- Geolocation lookups require an internet connection and depend on third-party API availability.
