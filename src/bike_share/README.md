# NYC bike-share analysis
The published comparison covers January 2020 through August 2026. Its 2026 trend comparisons use the corresponding months of the comparator year. See docs/bike-taxi-months.csv for the exact counts and links to the source documents.

Run "python src/compare_rides.py" from the repository root to reproduce the main results (Python 3.10+). The green-taxi counts inherit the existing fare dashboard’s inclusion criteria. The NYC bike counts are NYC DOT's Total Monthly Trips sheet. The supplementary rider panel uses monthly program reports; station snapshots count records in the independent NYC trip-history archives. Their counts may differ due to coverage and inclusion rules.

To refresh the station explorer, download a supported NYC monthly trip archive from https://citibikenyc.com/system-data. Run with pandas installed:
python src/bike_share/station_snapshot.py YYYY-MM downloaded.zip src/bike_share/station_months/YYYY-MM.json
python src/bike_share/render_stations.py

The comparison page uses embedded data; changing a CSV alone does not change its charts.
