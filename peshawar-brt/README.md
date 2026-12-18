Subtitle: Routes, stated frequency and coverage of the Peshawar BRT, from GTFS

# Peshawar BRT GTFS Service Data

Route, stop-spacing, coverage and timetable tables for the Peshawar BRT routes listed under TransPeshawar in the feed.

Built from the PakBus GTFS feed. The publisher's terms allow non-commercial use, so this dataset holds aggregates only: **no stop coordinates, no stop-level tables and no copy of the raw feed.**

The feed has no trips for Peshawar. Frequency and hours are the values stated in each route description, so they are approximate; stated_service_by_hour.csv is an estimate built from them.

Analysis by Muhammad Owais, transportation data scientist.

## Days covered

The feed calendar runs from Wed 16 Dec 2026 to Fri 15 Jan 2027 with the same pattern every week, so 'weekday' means any Monday to Friday and Saturday and Sunday are the weekend patterns in that calendar.

## Key numbers (same as the study page)

| Measure | Value |
|---|---|
| Routes | 10 (10 distinct alignments) |
| Networks in the feed | 1 |
| Stop locations (records within 60 m merged) | 95 |
| Route-km | 127.3 km (127.3 km of distinct alignments) |
| Median gap between stops | 638 m |
| Stop locations served by 2 or more routes | 40% |
| People within 500 m of a stop | 419,000 (11% of Peshawar District) |
| Routes with a timetable in the feed | 0 |
| Women-only routes | 0 |

## Files and columns

### lines.csv (1 KB)

One row per route, as on the study page, plus timetable figures where the feed has trips.

| Column | Meaning |
|---|---|
| city, route, route_name, network_in_feed | Route short and long name and the network (brand) the feed lists it under |
| women_only | True when the feed marks the route as women-only |
| stated_headway_min, stated_first, stated_last | Frequency and hours stated in the route description (Peshawar) |
| length_method, length_km | Length from the feed's route shape, or straight lines between stops where there is none |
| unique_stops, median_stop_spacing_m | Stop records served and the median straight-line gap between consecutive stops |
| weekday_departures_busier_direction, first/last_departure_busier_direction, median_headway_07_10_min | Study figures: weekday departures from the first stop in the busier direction, and the median gap between them from 07:00 to 10:00 |
| alignment_shared_with | Other routes serving nearly the same stops (80% overlap), for example a women-only service on a general route |
| weekday/saturday/sunday_trips_both_directions | Trips on a weekday, Saturday and Sunday in the feed calendar |
| first/last_departure_any_direction | First and last weekday trip start in either direction |
| peak_buses_per_hour, peak_hour, peak_headway_min | Most departures in one clock hour, busier direction, weekday |
| median_runtime_min, p90_runtime_min | End-to-end running time of weekday trips, busier direction |
| scheduled_speed_kmh | length_km divided by the median running time (approximate) |
| share_of_stop_times_marked_timepoint | Share of stop times the feed marks as exact; the rest are estimated by the feed |

### stated_service_by_hour.csv (8 KB)

Service implied by the stated frequency and hours. An estimate, not a timetable.

| Column | Meaning |
|---|---|
| route, route_name, hour | Route and clock hour |
| minutes_of_service | Minutes of that hour inside the stated hours |
| stated_headway_min | Stated gap between buses |
| estimated_buses_per_hour_one_direction | minutes_of_service divided by stated_headway_min |

### networks.csv (0 KB)

One row per network (service brand) in the feed for this city.

| Column | Meaning |
|---|---|
| network_name, routes, women_only_routes | Network and its routes |
| total_route_km, median_route_km, route_km_distinct_alignments | Route-km, with routes on the same alignment counted once in the last column |
| median_stop_spacing_m, stop_locations, routes_with_timetable | Stop spacing, stop locations (records within 60 m merged) and timetable coverage |

### catchment.csv (0 KB)

Population within 500 m (straight line) of a stop, by network.

| Column | Meaning |
|---|---|
| network, stops_in_area | Network and its stop records inside the study area |
| population_within_500m, share_of_area_population_pct | Kontur population estimate covered, and its share of the study area |

### stop_sharing.csv (0 KB)

How many stop locations are served by 1, 2, 3 or more routes.

| Column | Meaning |
|---|---|
| routes_at_location, stop_locations | Number of routes and how many stop locations have that number |

### fares_in_feed.csv (0 KB)

Single-journey fares the feed attaches to each network.

| Column | Meaning |
|---|---|
| network, fare_pkr | Network and fare in Pakistani rupees, or 'not in feed' |

### summary.json (2 KB)

Headline numbers.

| Column | Meaning |
|---|---|
| study_numbers | Exactly the figures on the study page and in its city_summary.csv |
| source | Publisher, feed id, download URL and date, SHA-256, feed calendar, licences |
| added_in_this_pack | Timetable figures that are in this pack but not on the study page |

### peshawar-brt-overview.png

Overview chart, used as the cover image.

## Ideas for analysis

- Compare morning headways across routes and find the ones where riders most need a timetable.
- Join the catchment table to census data for the same area.
- Compare the three Pakistan packs (Karachi, Islamabad CDA Metro, Peshawar BRT), built the same way.
- Check the feed against observed departures at one stop.

## Source and licence

- Routes, stops, timetables: PakBus GTFS feed, `mdb-3638` in the Mobility Database, https://pakbus.app/gtfs/pakbus.zip, downloaded 2026-12-18 (SHA-256 `10677193a36cc65d...`). The feed is compiled by PakBus and is marked as unofficial in the catalogue; it has not been checked against agency records.
- Licence of the feed: No open licence named. The publisher's data-use terms allow non-commercial use; revenue-generating use needs the publisher's permission. The raw feed is not redistributed in this repository.
- Population: Kontur Population: Pakistan, release 2026-12-01, CC BY 4.0. Boundaries: Kontur Boundaries / OpenStreetMap, ODbL 1.0.
- These tables are derived from the PakBus feed and are shared for non-commercial use only. Ask PakBus (https://pakbus.app/data) before any revenue-generating use.
- Suggested Kaggle licence: **Other (non-commercial)**, with the text above.

## Links

- Web page with the same numbers: https://datawithowais.github.io/pakistan-transit-open-data/peshawar.html
- Code that builds this dataset: https://github.com/datawithowais/transit-city-datasets
- Notebook: Peshawar BRT in 8 charts: routes, stated frequency and coverage
