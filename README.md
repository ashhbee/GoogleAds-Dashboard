# Google Ads Performance Dashboard

This repository showcases an end-to-end analytics workflow for Google Ads performance monitoring. It transforms raw advertising CSV exports into a structured dataset, loads it into PostgreSQL, and visualizes the results in Power BI to support campaign optimization decisions.

## What this project does

The dashboard helps answer practical marketing questions such as:

- Which asset groups need attention?
- Which search terms are strong enough to move into a dedicated Search campaign?
- Which assets should be refreshed or replaced?
- How healthy is the campaign overall?
- Where should effort be focused first?

## Dashboard highlights

The Power BI report includes:

- KPI cards for spend, revenue, conversions, impressions, CTR, ROAS, and CPA
- Campaign health scoring
- Spend vs. revenue trends
- ROAS and CTR trend analysis
- Asset group alerts
- Keyword opportunity alerts
- Asset refresh alerts

## Data pipeline

The workflow follows this path:

Raw CSV data → Python ETL → PostgreSQL → Power BI dashboard

## Repository structure

- [dashboard/Google_dashboard.pbix](dashboard/Google_dashboard.pbix) — Power BI dashboard file
- [python/etl.py](python/etl.py) — ETL logic for cleaning and preparing the data
- [python/load.py](python/load.py) — data loading workflow
- [python/database.py](python/database.py) — PostgreSQL connection configuration
- [python/requirements.txt](python/requirements.txt) — Python dependencies
- [data](data) — cleaned CSV files used for analysis
- [screenshots](screenshots) — screenshots of the dashboard output

## Getting started

1. Install Python dependencies from [python/requirements.txt](python/requirements.txt).
2. Update the PostgreSQL connection details in [python/database.py](python/database.py).
3. Run the ETL script:
   - `python python/etl.py`
4. Load the processed data into PostgreSQL:
   - `python python/load.py`
5. Open [dashboard/Google_dashboard.pbix](dashboard/Google_dashboard.pbix) to explore the dashboard.

## Data model

The project uses four main analytical tables:

- Campaign daily performance
- Asset group daily performance
- Search term daily performance
- Asset-level performance

## Notes

- The project is designed as a portfolio-style analytics example and can be adapted to a real Google Ads dataset.
- The repository includes sanitized sample data and should be connected to your own database settings before production use.
