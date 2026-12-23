# Ice Weeks

[Compare East Coast ice charts](https://coolcode.ca/iceweeks/)

Compare weekly East Coast total ice concentration charts issued by the Canadian Ice Service. Choose two winters and move through the same week of each. Open a chart PDF for the full-resolution map and legend.

<!-- coolcode:guide -->
Start on the latest week shared by two winters. Choose winters 2025–2026 and 2024–2025 and move to week 12 to compare the charts issued February 16, 2026 and February 17, 2025. If a week has a gap, jump to the nearest week with charts for both winters.
<!-- /coolcode:guide -->

The 22 numbered buttons show whether both, one or neither winter has a chart in that week. Hover or focus a button for the winter detail. The colours indicate coverage only. **Copy week link** pauses playback and preserves the two winter start years and the week number, starting at 1. For example, [compare week 12](https://coolcode.ca/iceweeks/#first=2025&second=2024&week=12).

## Machine-readable downloads

[Download the chart index as CSV](https://coolcode.ca/iceweeks/data/chart-index.csv) or [open the JSON](https://coolcode.ca/iceweeks/data/index.json). The CSV records the East Coast region, December start year, one-based winter week, issue date, preview, PDF, optional GIS link and index check date. These are file references. No concentration values are extracted from the map.

When the portal lists a Canadian Ice Service SIGRID3 shapefile archive for the same issue, the page links it separately from the PDF. Opening it contacts Polar View. A blank ZIP field indicates no matching catalogue link. The archive can contain coded ice polygons requiring GIS software and the provider’s metadata for interpretation. Use these records for historical analysis only.

## Chart source and coverage

The [Ice Logistics Portal](https://www.icelogistics.info/ice-charts?iceChartProductId=2213), maintained for the International Ice Charting Working Group, indexes the Canadian Ice Service East Coast concentration product (2213). Preview images and PDF files are served by the portal’s Polar View archive. Consult the [Canadian Ice Service archive guide](https://www.canada.ca/en/environment-climate-change/services/ice-forecasts-observations/latest-conditions/archive-overview/information-about-data.html) for information about Canadian ice analyses.

The index checks December through April from winter 2023–2024 onward. The app shows the available date range and the date of the latest catalogue check. Weekly bins start on December 1, with the last bin ending on April 30. The first bin always covers December 1–7. Leap years shift the later date labels by a day. Each panel shows the actual issue date, and all matching chart links appear if a bin has several issues. The starting pair takes the newest winter with an overlap, its most recent overlapping predecessor and their latest shared week. Empty weeks are retained. An empty chart indicates an index gap, which cannot establish ice-free conditions. Use the coastline to compare the same area across winters. A chart describes conditions analyzed for its issue date and belongs to a historical series.

The displayed retrieval date refers to the chart index. Opening the tool loads available preview images directly from Polar View, and opening a PDF contacts the same provider. The app stores no user selections.

## Maintenance

A weekly GitHub Actions job queries the catalogue in monthly windows, checks the series, provider, asset hosts, chart count and previously indexed dates, then publishes the updated snapshot. Some issues list a concentration chart PDF and a separate SIGRID3 ZIP under the same product label. The importer requires the portal to list a matching preview and PDF from series 2213 for the issue date. The offline build checks these pairs again. A missing or mismatched file reference stops publication and keeps the previous index available. Run `python3 scripts/refresh.py` to refresh locally. If the upstream site changes its product catalogue format, review the parser before replacing existing data. Keep tool.json and the marked guide above current with the scope of the app.

Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v`, and `python3 scripts/build.py`. Serve dist with `python3 -m http.server 8000 --directory dist`. CI exercises week and season selection, missing images and mobile layout in Chromium.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [refresh.yml](.github/workflows/refresh.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/iceweeks/actions) with the [published freshness data](https://coolcode.ca/iceweeks/data/index.json).
<!-- /schedule-reliability -->
