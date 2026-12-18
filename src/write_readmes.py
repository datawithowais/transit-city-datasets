"""Write README.md in each pack folder (also used as the Kaggle dataset description)."""
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from packs import ATLAS_PACKS, AUTHOR, CODE_URL, PAK_PACKS, REPO_ROOT, kaggle_slug  # noqa: E402


def d(x):
    return pd.Timestamp(x).strftime("%a %d %b %Y")


def hm(t):
    h, m = map(int, str(t).split(":"))
    return f"{h - 24:02d}:{m:02d} next day" if h >= 24 else f"{h:02d}:{m:02d}"


def size_kb(path):
    return f"{os.path.getsize(path) / 1024:,.0f} KB"


ATLAS_COLUMNS = {
    "lines.csv": ("One row per line.", [
        ("city, line, line_name", "City as named in the atlas; the line's public short name and long name from the feed"),
        ("color", "Line colour from the feed (hex), blank if the feed has none"),
        ("mode", "Transit mode from the GTFS route type"),
        ("stations", "Stations served on the sample weekday"),
        ("length_km", "Estimated line length: consecutive station pairs, corrected for curves with the feed's track shapes"),
        ("weekday_trips, saturday_trips, sunday_trips", "Train trips on each sample day, both directions"),
        ("peak_trains_per_hour, peak_hour", "Most departures in one clock hour at the line's busiest platform and direction (the count point), and that hour"),
        ("peak_headway_min", "60 divided by peak_trains_per_hour"),
        ("midday_trains_per_hour", "Average departures per hour at the count point, 11:00 to 14:00"),
        ("count_point, count_direction", "Station and direction where the peak was counted"),
        ("first_departure, last_departure", "First and last weekday trip start; hours above 24 are after midnight"),
        ("avg_speed_kmh", "Scheduled speed: trip distance over trip time, end to end, including station stops"),
        ("median_runtime_min, p90_runtime_min", "Median and 90th percentile end-to-end running time of weekday trips"),
    ]),
    "stations.csv": ("One row per station (parent station, or stops sharing a name where the feed has no parent stations).", [
        ("station_id", "Parent station id from the feed, or name:<stop name> when stations were grouped by name"),
        ("station_name, lat, lon", "Name and position (mean of the station's stops, 5 decimals)"),
        ("lines, n_lines", "Lines calling at the station on any sample day, and how many"),
        ("weekday_departures, saturday_departures, sunday_departures", "Train departures from the station on each sample day, all lines and directions (a train ending its trip there is not counted)"),
        ("weekday_peak_hour, weekday_peak_hour_departures", "Busiest clock hour at the station on the weekday and its departures"),
    ]),
    "station_departures_by_hour.csv": ("Departures per station and hour.", [
        ("station_id, station_name", "As in stations.csv"),
        ("hour", "Hour of the service day, 3 to 27 (24 = 00:00 to 00:59 after midnight)"),
        ("weekday_departures, saturday_departures, sunday_departures", "Departures in that hour on each sample day"),
    ]),
    "departures_by_hour.csv": ("Trips leaving their first station, per line, direction and hour.", [
        ("line, direction_id", "Line and the feed's direction code (na when the feed has none)"),
        ("direction", "'towards' the most common last station of that direction"),
        ("hour", "Hour of the service day, 3 to 27 (24 = 00:00 to 00:59 after midnight)"),
        ("weekday_trips_started, saturday_trips_started, sunday_trips_started", "Trips starting in that hour on each sample day"),
    ]),
    "peak_point_departures_by_hour.csv": ("Departures per clock hour at each line's count point: the table behind peak_trains_per_hour.", [
        ("line, count_point, count_direction", "Line and the platform and direction where it is counted"),
        ("clock_hour", "Clock hour 0 to 23"),
        ("weekday_departures, saturday_departures, sunday_departures", "Departures in that hour on each sample day"),
    ]),
    "trains_in_service_5min.csv": ("Trains running at each moment, counted every 5 minutes on a 24-hour clock.", [
        ("time", "HH:MM; trips running after midnight are added at the start of the day"),
        ("weekday_trains, saturday_trains, sunday_trains", "Trips between their first departure and last arrival at that moment"),
    ]),
    "trip_runtimes.csv": ("Scheduled end-to-end running time by line, direction, day and start hour.", [
        ("line, direction_id, direction, hour, day_type", "Group; hour is the service-day hour of the trip start"),
        ("trips", "Trips in the group"),
        ("median_runtime_min, p90_runtime_min", "Median and 90th percentile first departure to last arrival, minutes"),
        ("median_trip_km, median_stops, median_speed_kmh", "Median trip length, stops called at, and the implied speed"),
    ]),
    "summary.json": ("Headline numbers.", [
        ("atlas_numbers", "Exactly the figures on the atlas city page, including sample dates and data notes"),
        ("source", "Publisher, feed id, download URL and date, SHA-256 of the feed file, feed calendar"),
        ("added_in_this_pack", "Figures that are in this pack but not on the atlas page"),
    ]),
}

PAK_COLUMNS = {
    "lines.csv": ("One row per route, as on the study page, plus timetable figures where the feed has trips.", [
        ("city, route, route_name, network_in_feed", "Route short and long name and the network (brand) the feed lists it under"),
        ("women_only", "True when the feed marks the route as women-only"),
        ("stated_headway_min, stated_first, stated_last", "Frequency and hours stated in the route description (Peshawar)"),
        ("length_method, length_km", "Length from the feed's route shape, or straight lines between stops where there is none"),
        ("unique_stops, median_stop_spacing_m", "Stop records served and the median straight-line gap between consecutive stops"),
        ("weekday_departures_busier_direction, first/last_departure_busier_direction, median_headway_07_10_min", "Study figures: weekday departures from the first stop in the busier direction, and the median gap between them from 07:00 to 10:00"),
        ("alignment_shared_with", "Other routes serving nearly the same stops (80% overlap), for example a women-only service on a general route"),
        ("weekday/saturday/sunday_trips_both_directions", "Trips on a weekday, Saturday and Sunday in the feed calendar"),
        ("first/last_departure_any_direction", "First and last weekday trip start in either direction"),
        ("peak_buses_per_hour, peak_hour, peak_headway_min", "Most departures in one clock hour, busier direction, weekday"),
        ("median_runtime_min, p90_runtime_min", "End-to-end running time of weekday trips, busier direction"),
        ("scheduled_speed_kmh", "length_km divided by the median running time (approximate)"),
        ("share_of_stop_times_marked_timepoint", "Share of stop times the feed marks as exact; the rest are estimated by the feed"),
    ]),
    "departures_by_hour.csv": ("Trips leaving their first stop, per route, direction and clock hour.", [
        ("route, direction_id, direction", "Route, the feed's direction code, and the trip headsign"),
        ("hour", "Clock hour"),
        ("weekday_trips_started, saturday_trips_started, sunday_trips_started", "Trips starting in that hour"),
    ]),
    "buses_in_service_5min.csv": ("Buses running at each moment, every 5 minutes, routes with a timetable only.", [
        ("time", "HH:MM"),
        ("weekday_buses, saturday_buses, sunday_buses", "Trips between first departure and last arrival at that moment"),
    ]),
    "trip_runtimes.csv": ("Scheduled end-to-end running time by route, direction, day and start hour.", [
        ("route, direction_id, direction, hour, day_type", "Group"),
        ("trips, median_runtime_min, p90_runtime_min", "Trips in the group and their median and 90th percentile running time"),
    ]),
    "stated_service_by_hour.csv": ("Service implied by the stated frequency and hours. An estimate, not a timetable.", [
        ("route, route_name, hour", "Route and clock hour"),
        ("minutes_of_service", "Minutes of that hour inside the stated hours"),
        ("stated_headway_min", "Stated gap between buses"),
        ("estimated_buses_per_hour_one_direction", "minutes_of_service divided by stated_headway_min"),
    ]),
    "networks.csv": ("One row per network (service brand) in the feed for this city.", [
        ("network_name, routes, women_only_routes", "Network and its routes"),
        ("total_route_km, median_route_km, route_km_distinct_alignments", "Route-km, with routes on the same alignment counted once in the last column"),
        ("median_stop_spacing_m, stop_locations, routes_with_timetable", "Stop spacing, stop locations (records within 60 m merged) and timetable coverage"),
    ]),
    "catchment.csv": ("Population within 500 m (straight line) of a stop, by network.", [
        ("network, stops_in_area", "Network and its stop records inside the study area"),
        ("population_within_500m, share_of_area_population_pct", "Kontur population estimate covered, and its share of the study area"),
    ]),
    "stop_sharing.csv": ("How many stop locations are served by 1, 2, 3 or more routes.", [
        ("routes_at_location, stop_locations", "Number of routes and how many stop locations have that number"),
    ]),
    "fares_in_feed.csv": ("Single-journey fares the feed attaches to each network.", [
        ("network, fare_pkr", "Network and fare in Pakistani rupees, or 'not in feed'"),
    ]),
    "excluded_routes.csv": ("Routes under the Capital Development Authority left out because some stops lie outside Islamabad Capital Territory.", [
        ("route_short_name, reason", "Route and reason"),
    ]),
    "summary.json": ("Headline numbers.", [
        ("study_numbers", "Exactly the figures on the study page and in its city_summary.csv"),
        ("source", "Publisher, feed id, download URL and date, SHA-256, feed calendar, licences"),
        ("added_in_this_pack", "Timetable figures that are in this pack but not on the study page"),
    ]),
}


def files_section(folder, cols):
    out = ["## Files and columns", ""]
    for f, (what, cs) in cols.items():
        p = os.path.join(folder, f)
        if not os.path.exists(p):
            continue
        out += [f"### {f} ({size_kb(p)})", "", what, "", "| Column | Meaning |", "|---|---|"]
        out += [f"| {c} | {m} |" for c, m in cs]
        out.append("")
    pngs = [f for f in os.listdir(folder) if f.endswith(".png")]
    for f in pngs:
        out += [f"### {f}", "", "Overview chart, used as the cover image.", ""]
    return out


def atlas_readme(p):
    folder = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(folder, "summary.json"), encoding="utf-8"))
    A, src = S["atlas_numbers"], S["source"]
    lines = pd.read_csv(os.path.join(folder, "lines.csv"), dtype={"line": str})
    stn = pd.read_csv(os.path.join(folder, "stations.csv"))
    sub = f"Lines, stations and hourly service of the {p['network']}, from official GTFS"
    if len(sub) > 80:
        sub = f"Lines, stations and hourly service from the official {p['city']} GTFS"
    assert len(sub) <= 80, sub
    top = lines.sort_values("peak_trains_per_hour", ascending=False).iloc[0]
    L = [f"Subtitle: {sub}", "",
         f"# {p['kaggle_title']}", "",
         f"Scheduled service of the **{p['network']}** ({p['city']}, {A['country']}), read from the operator's "
         f"official GTFS timetable with the World Metro Atlas method. The tables describe {A['lines']} lines and "
         f"{A['stations']} stations on three sample days: how often trains run, when service starts and ends, how "
         "many trains are out at each moment, how long trips take and which stations have the most departures.", "",
         "All figures are scheduled service. They are not ridership and not what actually ran on the day.", "",
         f"Analysis by {AUTHOR}.", "",
         "## Sample days", "",
         f"- Weekday: {d(A['weekday_date'])}",
         f"- Saturday: {d(A['saturday_date'])}",
         f"- Sunday: {d(A['sunday_date'])}", "",
         "Each is the most common timetable of its kind (Tuesday to Thursday for the weekday) in an eight-week "
         "window from 18 Dec 2026, or in the weeks the feed covers, so one-off holidays are avoided.", "",
         "## Key numbers", "",
         "| Measure | Value |", "|---|---|",
         f"| Lines | {A['lines']} |",
         f"| Stations | {A['stations']} |",
         f"| Route length (estimate) | {A['route_km']:g} km |",
         f"| Train trips: weekday / Saturday / Sunday | {A['weekday_trips']:,} / {A['saturday_trips']:,} / {A['sunday_trips']:,} |",
         f"| Highest peak frequency | {A['max_peak_tph']} trains per hour (line {A['max_peak_line']}), every {A['best_peak_headway_min']:g} min |",
         f"| Median line peak frequency | {A['median_peak_tph']:g} trains per hour |",
         f"| First and last weekday departure | {hm(A['first_departure'])} to {hm(A['last_departure'])} |",
         f"| Trains in service at the busiest moment | {A['peak_trains_in_service']} at {A['peak_in_service_time']}; about {A['midday_in_service']} at midday |",
         f"| Average scheduled speed | {A['avg_speed_kmh']:g} km/h; average trip {A['avg_trip_km']:g} km in {A['avg_trip_min']:.0f} min |",
         f"| Station with most weekday departures | {stn.iloc[0]['station_name']} ({stn.iloc[0]['weekday_departures']:,}) |", "",
         "These match the atlas page for this city.", ""]
    if A.get("quality_notes"):
        L += ["## Data notes", ""] + [f"- {n}" for n in A["quality_notes"]] + [""]
    L += files_section(folder, ATLAS_COLUMNS)
    L += ["## Ideas for analysis", "",
          f"- Which lines could take more trains at the peak? "
          f"{top['line'] if 'line' in str(top['line']).lower() else 'Line ' + str(top['line'])} already runs "
          f"{top['peak_trains_per_hour']} an hour.",
          "- Compare weekday and Sunday service line by line, or hour by hour with `departures_by_hour.csv`.",
          "- Map `stations.csv` against population or jobs data to find areas near stations with thin service.",
          "- Use `trip_runtimes.csv` to see how running times change through the day.",
          "- Compare this city with the other packs in the series: the columns are the same.", "",
          "## Method in brief", "",
          "- Line: routes grouped by public short name. Station: parent station, or stops sharing a name.",
          "- Peak trains per hour: at each line's busiest platform and direction, the most departures in one clock hour.",
          "- Route length: straight lines between consecutive stations, scaled by the track-shape to straight-line ratio.",
          "- Speed: total trip distance over total trip time, end to end, including dwell at stations.",
          f"- Full method: {S['web_page'].rsplit('/cities/', 1)[0]}/method.html", "",
          "## Source and licence", "",
          f"- Publisher: {src['publisher']}",
          f"- Feed: `{src['feed_id']}` in the Mobility Database, {src['download_url']}",
          f"- Downloaded: {src['downloaded_utc']} UTC (feed calendar {src['feed_calendar_from']} to {src['feed_calendar_to']}); SHA-256 `{src['sha256'][:16]}...`",
          f"- Feed licence: {p['licence_url']}",
          f"- {p['licence_note']}",
          ]
    if p.get("stations_note"):
        L += [f"- stations.csv and station_departures_by_hour.csv: {p['stations_note']}"]
    L += [f"- Suggested Kaggle licence: **{p['kaggle_licence']}**", "",
          "## Links", "",
          f"- Web page with the same numbers: {S['web_page']}",
          f"- Code that builds this dataset: {CODE_URL}",
          f"- Notebook: {p['notebook_title']}", ""]
    open(os.path.join(folder, "README.md"), "w", encoding="utf-8").write("\n".join(L))


def pak_readme(p):
    folder = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(folder, "summary.json"), encoding="utf-8"))
    st, src, ad = S["study_numbers"], S["source"], S["added_in_this_pack"]
    subs = {"karachi": "Routes, stops and timetable coverage of Karachi buses and BRT, from GTFS",
            "islamabad": "Routes, frequency and coverage of the Islamabad CDA Metro bus network",
            "peshawar": "Routes, stated frequency and coverage of the Peshawar BRT, from GTFS"}
    scope = {
        "karachi": "the Karachi routes listed under the Sindh Mass Transit Authority agency entry in the feed: the "
                   "People's Bus Service and the routes the feed groups as Karachi Breeze (Green Line, Orange Line, "
                   "3-Exp, 4-PB). The feed's grouping is kept; it does not establish which public body operates each line.",
        "islamabad": "the Islamabad CDA Metro: the bus routes the feed lists under the Capital Development Authority "
                     "whose stops all lie inside Islamabad Capital Territory (250 m tolerance for boundary roads), "
                     "that is the Green Line and Blue Line Metro Bus routes and the CDA feeder routes. Four listed "
                     "routes with stops outside the territory are left out (see excluded_routes.csv). Services of any "
                     "other operator, and any route in a neighbouring province, are not included.",
        "peshawar": "the Peshawar BRT routes listed under TransPeshawar in the feed."}
    tt = {
        "karachi": f"Only {st['routes_with_timetable']} of {st['routes']} routes (the Green Line and 3-Exp) have a timetable in the feed; the timetable tables cover those two.",
        "islamabad": f"{st['routes_with_timetable']} of {st['routes']} routes have a weekday timetable in the feed. Only about {ad.get('share_of_stop_times_marked_timepoint', 0):.0%} of stop times are marked as exact timepoints, so running times are the feed's estimates.",
        "peshawar": "The feed has no trips for Peshawar. Frequency and hours are the values stated in each route description, so they are approximate; stated_service_by_hour.csv is an estimate built from them."}
    sub = subs[p["key"]]
    assert len(sub) <= 80, sub
    L = [f"Subtitle: {sub}", "", f"# {p['kaggle_title']}", "",
         f"Route, stop-spacing, coverage and timetable tables for {scope[p['key']]}", "",
         "Built from the PakBus GTFS feed. The publisher's terms allow non-commercial use, so this dataset holds "
         "aggregates only: **no stop coordinates, no stop-level tables and no copy of the raw feed.**", "",
         tt[p["key"]], "", f"Analysis by {AUTHOR}.", "",
         "## Days covered", "",
         f"The feed calendar runs from {d(src['feed_calendar_from'])} to {d(src['feed_calendar_to'])} with the same "
         "pattern every week, so 'weekday' means any Monday to Friday and Saturday and Sunday are the weekend "
         "patterns in that calendar.", "",
         "## Key numbers (same as the study page)", "", "| Measure | Value |", "|---|---|",
         f"| Routes | {st['routes']} ({st['distinct_alignments']} distinct alignments) |",
         f"| Networks in the feed | {st['networks']} |",
         f"| Stop locations (records within 60 m merged) | {st['stop_locations']} |",
         f"| Route-km | {st['total_route_km']:g} km ({st['route_km_distinct_alignments']:g} km of distinct alignments) |",
         f"| Median gap between stops | {st['median_stop_spacing_m']:g} m |",
         f"| Stop locations served by 2 or more routes | {st['stop_locations_2plus_routes_pct']:g}% |",
         f"| People within 500 m of a stop | {st['population_within_500m']:,} ({st['share_within_500m_pct']:g}% of {st['study_area']}) |",
         f"| Routes with a timetable in the feed | {st['routes_with_timetable']} |",
         f"| Women-only routes | {st['women_only_routes']} |", ""]
    if ad:
        L += ["Added in this pack (routes with a timetable only):", "",
              f"- Trips: {ad['weekday_trips_both_directions']} on a weekday, {ad['saturday_trips_both_directions']} on Saturday, {ad['sunday_trips_both_directions']} on Sunday",
              f"- First and last weekday departure: {ad['weekday_first_departure']} to {ad['weekday_last_departure']}",
              f"- Buses in service at the busiest moment: {ad['peak_buses_in_service_weekday']} at {ad['peak_in_service_time']}", ""]
    L += files_section(folder, PAK_COLUMNS)
    L += ["## Ideas for analysis", "",
          "- Compare morning headways across routes and find the ones where riders most need a timetable.",
          "- Join the catchment table to census data for the same area.",
          "- Compare the three Pakistan packs (Karachi, Islamabad CDA Metro, Peshawar BRT), built the same way.",
          "- Check the feed against observed departures at one stop.", "",
          "## Source and licence", "",
          f"- Routes, stops, timetables: PakBus GTFS feed, `{src['feed_id']}` in the Mobility Database, {src['download_url']}, downloaded {src['downloaded_on']} (SHA-256 `{src['sha256'][:16]}...`). The feed is compiled by PakBus and is marked as unofficial in the catalogue; it has not been checked against agency records.",
          f"- Licence of the feed: {src['licence']}",
          f"- Population: {src['population']}. Boundaries: {src['boundaries']}.",
          "- These tables are derived from the PakBus feed and are shared for non-commercial use only. Ask PakBus (https://pakbus.app/data) before any revenue-generating use.",
          "- Suggested Kaggle licence: **Other (non-commercial)**, with the text above.", "",
          "## Links", "",
          f"- Web page with the same numbers: {S['web_page']}",
          f"- Code that builds this dataset: {CODE_URL}",
          f"- Notebook: {p['notebook_title']}", ""]
    open(os.path.join(folder, "README.md"), "w", encoding="utf-8").write("\n".join(L))


if __name__ == "__main__":
    for p in ATLAS_PACKS:
        atlas_readme(p)
    for p in PAK_PACKS:
        pak_readme(p)
    print("readmes written")


def top_readme():
    rows = []
    for p in ATLAS_PACKS + PAK_PACKS:
        folder = os.path.join(REPO_ROOT, p["slug"])
        S = json.load(open(os.path.join(folder, "summary.json"), encoding="utf-8"))
        size = sum(os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)) / 1024
        lic = p.get("kaggle_licence", "Other (non-commercial)")
        rows.append(f"| [{p['slug']}]({p['slug']}/README.md) | {p['network']} | {p['kaggle_title']} | "
                    f"{size:,.0f} KB | {lic} | [page]({S['web_page']}) | [notebook](notebooks/{p['slug']}.ipynb) |")
    L = ["# Transit city datasets", "",
         "Ready-to-use tables of scheduled public transport service for eleven cities, one folder per city, each "
         "with a Kaggle-style description and a notebook that charts it. Every number comes from an open GTFS "
         "timetable and matches the web page it was first published on.", "",
         f"By {AUTHOR}.", "",
         "| Folder | Network | Kaggle dataset title | Size | Suggested Kaggle licence | Web page | Notebook |",
         "|---|---|---|---|---|---|---|", *rows, "",
         "## Two families of packs", "",
         "- **World Metro Atlas cities** (Paris, New York, Tokyo Toei, Madrid, Berlin, Santiago, Bangkok, Kuala "
         "Lumpur): lines, stations with coordinates, departures by hour, trains in service every 5 minutes and trip "
         "running times. Built with the atlas method (`src/atlas_method`, copied from the World Metro Atlas "
         "repository) on the same feed files and sample days, and checked against the published atlas outputs.",
         "- **Pakistan cities** (Karachi bus network, Islamabad CDA Metro, Peshawar BRT): routes, stop spacing, "
         "walking catchment and, where the feed has trips, departures by hour, buses in service and running times. "
         "The route selection is read from the published study outputs, so it is exactly the study's selection. "
         "The source feed's terms allow non-commercial use, so these packs hold aggregates only: no stop "
         "coordinates and no stop-level tables.", "",
         "## Rebuild", "",
         "```",
         "pip install -r requirements.txt",
         "py -3 src/build_atlas_packs.py        # needs the raw atlas feeds (WMA_DATA)",
         "py -3 src/build_pakistan_packs.py     # needs the PakBus feed (PTOD_RAW) and the study outputs (PTOD_REPO)",
         "py -3 src/write_readmes.py",
         "py -3 src/make_notebooks.py",
         "py -3 src/run_notebooks.py           # executes the notebooks in place",
         "```", "",
         "Raw feeds are not included in this repository. Download them from the Mobility Database with the feed ids "
         "given in each pack's README.", "",
         "## Kaggle", "",
         "`notebooks/TITLES.csv` lists, for each pack, the Kaggle dataset title (at most 50 characters), the "
         "notebook title and the input path Kaggle will create from the title. The notebooks find their data "
         "under `/kaggle/input` automatically and fall back to the local pack folder.", "",
         "## Licence", "",
         "Code: MIT (see `LICENSE`). Data: each folder keeps the licence of its source feed, stated in its README. "
         "The Pakistan packs are for non-commercial use only.", ""]
    open(os.path.join(REPO_ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(L))


top_readme()
