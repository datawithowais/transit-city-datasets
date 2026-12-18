Subtitle: Lines, stations and hourly service of the Toei Subway, from official GTFS

# Tokyo Toei Subway GTFS Service Data

Scheduled service of the **Toei Subway** (Tokyo, Japan), read from the operator's official GTFS timetable with the World Metro Atlas method. The tables describe 4 lines and 99 stations on three sample days: how often trains run, when service starts and ends, how many trains are out at each moment, how long trips take and which stations have the most departures.

All figures are scheduled service. They are not ridership and not what actually ran on the day.

Analysis by Muhammad Owais, transportation data scientist.

## Sample days

- Weekday: Tue 19 Jan 2027
- Saturday: Sat 16 Jan 2027
- Sunday: Sun 10 Jan 2027

Each is the most common timetable of its kind (Tuesday to Thursday for the weekday) in an eight-week window from 18 Dec 2026, or in the weeks the feed covers, so one-off holidays are avoided.

## Key numbers

| Measure | Value |
|---|---|
| Lines | 4 |
| Stations | 99 |
| Route length (estimate) | 102.6 km |
| Train trips: weekday / Saturday / Sunday | 1,904 / 1,708 / 1,708 |
| Highest peak frequency | 21 trains per hour (line Asakusa Line), every 2.9 min |
| Median line peak frequency | 18 trains per hour |
| First and last weekday departure | 05:00 to 00:25 next day |
| Trains in service at the busiest moment | 134 at 08:45; about 78 at midday |
| Average scheduled speed | 28.1 km/h; average trip 21.9 km in 47 min |
| Station with most weekday departures | Daimon (928) |

These match the atlas page for this city.

## Data notes

- Most trips have no shape (track geometry), so distances use straight lines between stations and understate the real length.
- The feed has no parent stations, so stations were counted by unique stop name.

## Files and columns

### lines.csv (1 KB)

One row per line.

| Column | Meaning |
|---|---|
| city, line, line_name | City as named in the atlas; the line's public short name and long name from the feed |
| color | Line colour from the feed (hex), blank if the feed has none |
| mode | Transit mode from the GTFS route type |
| stations | Stations served on the sample weekday |
| length_km | Estimated line length: consecutive station pairs, corrected for curves with the feed's track shapes |
| weekday_trips, saturday_trips, sunday_trips | Train trips on each sample day, both directions |
| peak_trains_per_hour, peak_hour | Most departures in one clock hour at the line's busiest platform and direction (the count point), and that hour |
| peak_headway_min | 60 divided by peak_trains_per_hour |
| midday_trains_per_hour | Average departures per hour at the count point, 11:00 to 14:00 |
| count_point, count_direction | Station and direction where the peak was counted |
| first_departure, last_departure | First and last weekday trip start; hours above 24 are after midnight |
| avg_speed_kmh | Scheduled speed: trip distance over trip time, end to end, including station stops |
| median_runtime_min, p90_runtime_min | Median and 90th percentile end-to-end running time of weekday trips |

### stations.csv (8 KB)

One row per station (parent station, or stops sharing a name where the feed has no parent stations).

| Column | Meaning |
|---|---|
| station_id | Parent station id from the feed, or name:<stop name> when stations were grouped by name |
| station_name, lat, lon | Name and position (mean of the station's stops, 5 decimals) |
| lines, n_lines | Lines calling at the station on any sample day, and how many |
| weekday_departures, saturday_departures, sunday_departures | Train departures from the station on each sample day, all lines and directions (a train ending its trip there is not counted) |
| weekday_peak_hour, weekday_peak_hour_departures | Busiest clock hour at the station on the weekday and its departures |

### station_departures_by_hour.csv (80 KB)

Departures per station and hour.

| Column | Meaning |
|---|---|
| station_id, station_name | As in stations.csv |
| hour | Hour of the service day, 3 to 27 (24 = 00:00 to 00:59 after midnight) |
| weekday_departures, saturday_departures, sunday_departures | Departures in that hour on each sample day |

### departures_by_hour.csv (7 KB)

Trips leaving their first station, per line, direction and hour.

| Column | Meaning |
|---|---|
| line, direction_id | Line and the feed's direction code (na when the feed has none) |
| direction | 'towards' the most common last station of that direction |
| hour | Hour of the service day, 3 to 27 (24 = 00:00 to 00:59 after midnight) |
| weekday_trips_started, saturday_trips_started, sunday_trips_started | Trips starting in that hour on each sample day |

### peak_point_departures_by_hour.csv (5 KB)

Departures per clock hour at each line's count point: the table behind peak_trains_per_hour.

| Column | Meaning |
|---|---|
| line, count_point, count_direction | Line and the platform and direction where it is counted |
| clock_hour | Clock hour 0 to 23 |
| weekday_departures, saturday_departures, sunday_departures | Departures in that hour on each sample day |

### trains_in_service_5min.csv (4 KB)

Trains running at each moment, counted every 5 minutes on a 24-hour clock.

| Column | Meaning |
|---|---|
| time | HH:MM; trips running after midnight are added at the start of the day |
| weekday_trains, saturday_trains, sunday_trains | Trips between their first departure and last arrival at that moment |

### trip_runtimes.csv (33 KB)

Scheduled end-to-end running time by line, direction, day and start hour.

| Column | Meaning |
|---|---|
| line, direction_id, direction, hour, day_type | Group; hour is the service-day hour of the trip start |
| trips | Trips in the group |
| median_runtime_min, p90_runtime_min | Median and 90th percentile first departure to last arrival, minutes |
| median_trip_km, median_stops, median_speed_kmh | Median trip length, stops called at, and the implied speed |

### summary.json (2 KB)

Headline numbers.

| Column | Meaning |
|---|---|
| atlas_numbers | Exactly the figures on the atlas city page, including sample dates and data notes |
| source | Publisher, feed id, download URL and date, SHA-256 of the feed file, feed calendar |
| added_in_this_pack | Figures that are in this pack but not on the atlas page |

### tokyo-toei-subway-overview.png

Overview chart, used as the cover image.

## Ideas for analysis

- Which lines could take more trains at the peak? Asakusa Line already runs 21 an hour.
- Compare weekday and Sunday service line by line, or hour by hour with `departures_by_hour.csv`.
- Map `stations.csv` against population or jobs data to find areas near stations with thin service.
- Use `trip_runtimes.csv` to see how running times change through the day.
- Compare this city with the other packs in the series: the columns are the same.

## Method in brief

- Line: routes grouped by public short name. Station: parent station, or stops sharing a name.
- Peak trains per hour: at each line's busiest platform and direction, the most departures in one clock hour.
- Route length: straight lines between consecutive stations, scaled by the track-shape to straight-line ratio.
- Speed: total trip distance over total trip time, end to end, including dwell at stations.
- Full method: https://datawithowais.github.io/world-metro-atlas/method.html

## Source and licence

- Publisher: Tokyo Metropolitan Bureau of Transportation - Toei Train
- Feed: `mdb-3176` in the Mobility Database, https://files.mobilitydatabase.org/mdb-3176/latest.zip
- Downloaded: 2026-12-18 09:20 UTC (feed calendar 2026-11-21 to 2027-12-31); SHA-256 `6f1287ad797be667...`
- Feed licence: https://creativecommons.org/licenses/by/4.0/
- The feed is published under CC BY 4.0 by the Tokyo Metropolitan Bureau of Transportation. Credit the Bureau when reusing these tables. On Kaggle choose CC BY 4.0.
- Suggested Kaggle licence: **CC BY 4.0**

## Links

- Web page with the same numbers: https://datawithowais.github.io/world-metro-atlas/cities/tokyo-toei.html
- Code that builds this dataset: https://github.com/datawithowais/transit-city-datasets
- Notebook: Tokyo Toei subway in 10 charts: frequency, service hours and busiest stations
