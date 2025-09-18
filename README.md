# Online Retail Dashboard

This project provides a lightweight, front-end only dashboard for the classic Online Retail dataset. It converts the original `Online_Retail.csv` into a SQLite database and then into aggregated JSON used by a line chart (running revenue) and a choropleth map (revenue by country for the last 12 months of data).

## Contents

| File | Purpose |
|------|---------|
| `Online_Retail.csv` | Original source data (not tracked for large repos normally) |
| `csv_to_sqlite.py` | Creates `online_retail.db` from the CSV |
| `online_retail.db` | SQLite database with the raw table `online_retail` |
| `prepare_dashboard_data.py` | Aggregates data and produces `dashboard_data.csv` + `dashboard_data.json` |
| `dashboard_data.json` | JSON consumed by the dashboard front-end |
| `index.html` | Front-end dashboard (line chart + map) |

## Prerequisites

Python 3.9+ (for data prep scripts) and `pip` (if you need to install pandas).

Install dependencies (only `pandas` is required):

```bash
pip install pandas
```

## 1. Create the SQLite database

If you have not already generated `online_retail.db`:

```bash
python3 csv_to_sqlite.py
```

This reads `Online_Retail.csv` and writes a table named `online_retail` to `online_retail.db`.

## 2. Generate aggregated dashboard data

```bash
python3 prepare_dashboard_data.py
```

This creates:

* `dashboard_data.csv` – long-form combined daily + country data
* `dashboard_data.json` – structured JSON with:
	* `timeSeries`: per-day revenue and running total
	* `countrySalesLastYear`: revenue per country for the last 365 days of data

## 3. Launch the front-end dashboard

Because the dashboard is static, you only need a simple HTTP server so the browser can fetch `dashboard_data.json` (direct `file://` may be blocked by CORS in some browsers).

From the project root:

```bash
python3 -m http.server 8000
```

Then open: http://localhost:8000/

## 4. Features

* Running cumulative revenue line (Chart.js) with optional daily revenue overlay
* Country choropleth (last 12 months) using TopoJSON world map
* Responsive dark UI, no build step

## 5. Regenerating Data

If the source CSV changes, just re-run:

```bash
python3 csv_to_sqlite.py
python3 prepare_dashboard_data.py
```

## 6. Assumptions

* Currency assumed GBP (original dataset convention)
* Negative revenues (returns) are included in daily aggregation
* Country revenue window = last 365 days from max invoice date in dataset

## 7. Possible Enhancements

* Add filtering by year / month
* Interactive tooltips on map (custom panel instead of alert)
* Add average order value / distinct customers KPIs
* Replace naive projection with d3-geo for better accuracy
* Add caching / service worker for offline viewing

## License

Provided for educational / analytical demonstration purposes. Under permissive terms (add a proper license file as needed).
