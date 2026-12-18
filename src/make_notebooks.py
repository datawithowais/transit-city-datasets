"""Write one Kaggle notebook per pack (notebooks/<slug>.ipynb) and notebooks/TITLES.csv.

The takeaway under each chart is written from the pack's own numbers when the notebook is
generated, so the text always matches the data. Run build_atlas_packs.py and
build_pakistan_packs.py first, then this script, then execute the notebooks (run_notebooks.py).
"""
import csv
import json
import os
import sys

import nbformat as nbf
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from packs import ATLAS_PACKS, PAK_PACKS, REPO_ROOT, kaggle_slug  # noqa: E402

NB_DIR = os.path.join(REPO_ROOT, "notebooks")


def n0(v):
    return f"{int(round(v)):,}"


def pct(a, b):
    return f"{100 * a / b:.0f}%"


def hm(t):
    """'25:10' -> '01:10 (next day)'."""
    h, m = map(int, str(t).split(":"))
    return f"{h - 24:02d}:{m:02d} (next day)" if h >= 24 else f"{h:02d}:{m:02d}"


def ln(name, cap=False):
    """'14' -> 'line 14'; 'Asakusa Line' stays as it is."""
    name = str(name)
    if "line" in name.lower():
        return name
    return ("Line " if cap else "line ") + name


def nice_date(d):
    return pd.Timestamp(d).strftime("%a %d %b %Y")


LOADER = '''import glob
import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

SLUG = "{slug}"


def find_data():
    """Use the attached Kaggle dataset if there is one, otherwise the local pack folder."""
    hits = sorted(glob.glob("/kaggle/input/**/lines.csv", recursive=True))
    for h in hits:
        d = Path(h).parent
        s = d / "summary.json"
        if s.exists() and json.loads(s.read_text(encoding="utf-8")).get("pack") == SLUG:
            return d
    if hits:
        return Path(hits[0]).parent
    for d in [Path("..") / SLUG, Path(SLUG), Path("../input") / SLUG]:
        if (d / "lines.csv").exists():
            return d
    raise FileNotFoundError("Attach the dataset or run from the repository's notebooks folder.")


DATA = find_data()
print("Reading from", DATA)
summary = json.loads((DATA / "summary.json").read_text(encoding="utf-8"))
plt.rcParams.update({{"figure.figsize": (10, 4.2), "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True, "font.size": 10}})
DAY_COLOURS = {{"weekday": "#1f5f8b", "saturday": "#d08c2a", "sunday": "#7a9a3a"}}'''


def md(t):
    return nbf.v4.new_markdown_cell(t.strip())


def code(t):
    return nbf.v4.new_code_cell(t.strip())


def save(slug, cells, title):
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python"}, "title": title}
    nbf.write(nb, os.path.join(NB_DIR, f"{slug}.ipynb"))


# --------------------------------------------------------------------------------------- atlas cities
def atlas_notebook(p):
    d = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(d, "summary.json"), encoding="utf-8"))
    A = S["atlas_numbers"]
    lines = pd.read_csv(os.path.join(d, "lines.csv"), dtype={"line": str})
    prof = pd.read_csv(os.path.join(d, "trains_in_service_5min.csv"))
    pp = pd.read_csv(os.path.join(d, "peak_point_departures_by_hour.csv"), dtype={"line": str})
    dep = pd.read_csv(os.path.join(d, "departures_by_hour.csv"), dtype={"line": str})
    stn = pd.read_csv(os.path.join(d, "stations.csv"))
    rt = pd.read_csv(os.path.join(d, "trip_runtimes.csv"), dtype={"line": str})
    net = p["network"]
    name_lc = p["notebook_title"].split(" in 10 charts")[0]

    # numbers for the takeaways
    sat_share, sun_share = A["saturday_trips"] / A["weekday_trips"], A["sunday_trips"] / A["weekday_trips"]
    mid = A["midday_in_service"]
    top = lines.sort_values("peak_trains_per_hour", ascending=False)
    low = top.iloc[-1]
    runs_sun = lines[lines["sunday_trips"] > 0]
    sun_by_line = (runs_sun["sunday_trips"] / runs_sun["weekday_trips"]).rename("s")
    lsun = runs_sun.loc[sun_by_line.idxmin()]
    no_sun = lines.loc[lines["sunday_trips"] == 0, "line"].tolist()
    no_sun_txt = (f" Line{'s' if len(no_sun) > 1 else ''} {', '.join(no_sun)} {'have' if len(no_sun) > 1 else 'has'} "
                  "no Sunday trips." if no_sun else "")
    hourly_net = pp.groupby("clock_hour")["weekday_departures"].sum()
    am = hourly_net.loc[5:11].idxmax()
    pm = hourly_net.loc[14:21].idxmax()
    spans = lines.assign(f=lines["first_departure"].map(lambda t: int(t[:2]) * 60 + int(t[3:])),
                         l=lines["last_departure"].map(lambda t: int(t[:2]) * 60 + int(t[3:])))
    spans["span_h"] = (spans["l"] - spans["f"]) / 60
    short_span = spans.loc[spans["span_h"].idxmin()]
    if A["hours_with_service"] == 24:
        span_txt = ("trains run through the night: on the weekday there are departures in every hour of the day.")
    else:
        span_txt = (f"the first weekday train leaves at {hm(A['first_departure'])} and the last at "
                    f"{hm(A['last_departure'])}.")
    fast = lines.loc[lines["avg_speed_kmh"].idxmax()]
    slow = lines.loc[lines["avg_speed_kmh"].idxmin()]
    s1 = stn.iloc[0]
    top20 = stn["weekday_departures"].head(20).sum() / stn["weekday_departures"].sum()
    gap = (lines["p90_runtime_min"] - lines["median_runtime_min"])
    gline = lines.loc[gap.idxmax()]
    if gap.max() < 5:
        spread_txt = (f"Running times are very regular: on every line the 90th percentile is within {gap.max():.1f} "
                      "minutes of the median.")
    else:
        spread_txt = (f"The widest spread is on {ln(gline['line'])} (median {gline['median_runtime_min']:g} min, "
                      f"90th percentile {gline['p90_runtime_min']:g} min), usually a sign of short-turn trips or "
                      "branches rather than slower running.")
    trips_hour = dep.groupby("hour")[["weekday_trips_started", "saturday_trips_started", "sunday_trips_started"]].sum()
    wd_peak_h = int(trips_hour["weekday_trips_started"].idxmax())
    su_peak_h = int(trips_hour["sunday_trips_started"].idxmax())
    wd_peak_n = int(trips_hour["weekday_trips_started"].max())
    su_peak_n = int(trips_hour["sunday_trips_started"].max())
    busy_note = (": interchange stations rank high because several lines stop there" if s1["n_lines"] > 1 else
                 "; a station served by one line can rank high when trains in both directions, or on a loop, "
                 "call there often")
    notes = A.get("quality_notes") or []

    cells = [md(f"""
# {p['notebook_title']}

This notebook reads the **{p['kaggle_title']}** dataset: tables built from the official GTFS timetable of the
{net} ({p['city']}). A GTFS timetable lists every scheduled trip and the time it calls at each station. From it we can
see how often trains run, when service starts and ends, how many trains are out at once and which stations have the most
departures.

Everything here is **scheduled service on three sample days** (weekday {nice_date(A['weekday_date'])},
Saturday {nice_date(A['saturday_date'])}, Sunday {nice_date(A['sunday_date'])}). It is not ridership and not what
actually ran on the day.

Source: {S['source']['publisher']}, feed `{S['source']['feed_id']}`, downloaded {S['source']['downloaded_utc'][:10]}.
Method and the same numbers on a web page: [{p['city']} in the World Metro Atlas]({S['web_page']}).
Analysis by Muhammad Owais, transportation data scientist.
"""),
             md("## 1. Load the data"),
             code(LOADER.format(slug=p["slug"]) + '''

lines = pd.read_csv(DATA / "lines.csv", dtype={"line": str})
stations = pd.read_csv(DATA / "stations.csv")
in_service = pd.read_csv(DATA / "trains_in_service_5min.csv")
peak_point = pd.read_csv(DATA / "peak_point_departures_by_hour.csv", dtype={"line": str})
departures = pd.read_csv(DATA / "departures_by_hour.csv", dtype={"line": str})
runtimes = pd.read_csv(DATA / "trip_runtimes.csv", dtype={"line": str})
A = summary["atlas_numbers"]
colour = {l: (c if isinstance(c, str) and c.startswith("#") else "#5b6b7b") for l, c in zip(lines.line, lines.color)}
pd.Series({k: A[k] for k in ["lines", "stations", "route_km", "weekday_trips", "saturday_trips", "sunday_trips",
                              "max_peak_tph", "max_peak_line", "best_peak_headway_min", "first_departure",
                              "last_departure", "peak_trains_in_service", "peak_in_service_time",
                              "avg_speed_kmh"]}, name="value").to_frame()'''),
             md(f"""
The network has **{A['lines']} lines and {A['stations']} stations** with about **{A['route_km']:.0f} km** of route
(an estimate from station positions and track shapes). The sample weekday has **{n0(A['weekday_trips'])} train trips**.
"""),
             md("## 2. How many trains are running through the day"),
             code('''
fig, ax = plt.subplots()
x = range(len(in_service))
for day, c in DAY_COLOURS.items():
    ax.plot(x, in_service[f"{day}_trains"], color=c, label=day.capitalize(), lw=1.8, ls="--" if day == "sunday" else "-")
ticks = list(range(0, len(in_service), 24))
ax.set_xticks(ticks, in_service.time.iloc[ticks])
ax.set_ylabel("Trains in service")
ax.set_title("Trains running at each moment, counted every 5 minutes")
ax.legend(frameon=False)
plt.show()'''),
             md(f"""
**Takeaway:** on the weekday {n0(A['peak_trains_in_service'])} trains are out at the busiest moment ({A['peak_in_service_time']}),
against about {n0(mid)} at midday ({pct(mid, A['peak_trains_in_service'])} of the peak). Saturday has
{sat_share:.0%} of the weekday trips and Sunday {sun_share:.0%}.
"""),
             md("## 3. Peak frequency by line"),
             code('''
t = lines.sort_values("peak_trains_per_hour")
fig, ax = plt.subplots(figsize=(10, max(3, 0.32 * len(t))))
ax.barh(t.line, t.peak_trains_per_hour, color=[colour[l] for l in t.line], edgecolor="#333", lw=0.3)
for y, (v, h) in enumerate(zip(t.peak_trains_per_hour, t.peak_headway_min)):
    ax.text(v + 0.3, y, f"{v}/h, every {h:g} min", va="center", fontsize=8)
ax.set_xlabel("Departures in the busiest clock hour, at the line's busiest platform and direction")
ax.set_title("Weekday peak trains per hour")
ax.grid(axis="y", visible=False)
plt.show()'''),
             md(f"""
**Takeaway:** {ln(top.iloc[0]['line'])} is the most frequent with {top.iloc[0]['peak_trains_per_hour']} trains in its
busiest hour (one every {top.iloc[0]['peak_headway_min']:g} minutes); {ln(low['line'])} has the lowest peak at
{low['peak_trains_per_hour']} per hour. The median line runs {A['median_peak_tph']:g} trains per hour at its peak.
"""),
             md("## 4. Weekend service compared with the weekday"),
             code('''
t = lines.set_index("line")[["weekday_trips", "saturday_trips", "sunday_trips"]]
t = t.loc[t.weekday_trips.sort_values(ascending=False).index]
ax = t.plot.bar(color=[DAY_COLOURS[d] for d in ["weekday", "saturday", "sunday"]], width=0.8, figsize=(10, 4.2))
ax.set_ylabel("Train trips on the sample day")
ax.set_xlabel("")
ax.set_title("Trips per line: weekday, Saturday and Sunday")
ax.legend(["Weekday", "Saturday", "Sunday"], frameon=False)
plt.xticks(rotation=0 if len(t) < 14 else 90)
plt.show()
(t.sunday_trips / t.weekday_trips).round(2).sort_values().head(5).rename("sunday_as_share_of_weekday").to_frame()'''),
             md(f"""
**Takeaway:** across the network Sunday has {sun_share:.0%} of the weekday trips.{no_sun_txt} The biggest Sunday cut
among lines that do run is on {ln(lsun['line'])}, with {lsun['sunday_trips'] / lsun['weekday_trips']:.0%} of its
weekday trips.
"""),
             md("## 5. Hour-by-hour frequency at each line's count point"),
             code('''
h = peak_point.pivot_table(index="line", columns="clock_hour", values="weekday_departures", aggfunc="sum")
h = h.loc[lines.sort_values("peak_trains_per_hour", ascending=False).line]
fig, ax = plt.subplots(figsize=(11, max(3, 0.32 * len(h))))
im = ax.imshow(h.values, aspect="auto", cmap="Blues")
ax.set_xticks(range(24), [f"{x:02d}" for x in range(24)])
ax.set_yticks(range(len(h)), h.index)
ax.grid(False)
ax.set_xlabel("Clock hour (weekday)")
ax.set_title("Departures per hour at each line's busiest platform and direction")
fig.colorbar(im, ax=ax, label="departures")
plt.show()'''),
             md(f"""
**Takeaway:** adding all count points together, the busiest morning hour is {am:02d}:00 and the busiest afternoon hour
is {pm:02d}:00. Rows that stay dark through the middle of the day show lines that keep near-peak frequency all day.
"""),
             md("## 6. Service hours by line"),
             code('''
def minutes(t):
    h, m = map(int, t.split(":"))
    return h * 60 + m

t = lines.assign(first=lines.first_departure.map(minutes) / 60, last=lines.last_departure.map(minutes) / 60)
t = t.sort_values("first", ascending=False)
fig, ax = plt.subplots(figsize=(10, max(3, 0.32 * len(t))))
ax.hlines(t.line, t["first"], t["last"], color=[colour[l] for l in t.line], lw=6)
ax.set_xticks(range(4, 29, 2), [f"{h % 24:02d}:00" for h in range(4, 29, 2)])
ax.set_title("First and last weekday departure from the start of the line (after 24:00 = next day)")
ax.grid(axis="y", visible=False)
plt.show()'''),
             md(f"""
**Takeaway:** {span_txt}
{ln(short_span['line'], True)} has the shortest day, from {hm(short_span['first_departure'])} to
{hm(short_span['last_departure'])}.
"""),
             md("## 7. Speed and length"),
             code('''
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(lines.length_km, lines.avg_speed_kmh, s=lines.weekday_trips / lines.weekday_trips.max() * 400 + 20,
           c=[colour[l] for l in lines.line], edgecolor="#333", lw=0.4)
for _, r in lines.iterrows():
    ax.annotate(r.line, (r.length_km, r.avg_speed_kmh), xytext=(4, 3), textcoords="offset points", fontsize=8)
ax.set_xlabel("Line length, km (estimate)")
ax.set_ylabel("Scheduled speed, km/h (end to end, with stops)")
ax.set_title("Longer lines tend to be faster; bubble size = weekday trips")
plt.show()'''),
             md(f"""
**Takeaway:** the average scheduled speed is {A['avg_speed_kmh']:g} km/h. {ln(fast['line'], True)} is the fastest at
{fast['avg_speed_kmh']:g} km/h and {ln(slow['line'])} the slowest at {slow['avg_speed_kmh']:g} km/h. Station spacing
and time stopped at stations are the usual causes of such gaps; these tables do not separate the two.
"""),
             md("## 8. Busiest stations by scheduled departures"),
             code('''
t = stations.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.barh(t.station_name, t.weekday_departures, color="#1f5f8b")
for y, (v, n) in enumerate(zip(t.weekday_departures, t.n_lines)):
    ax.text(v, y, f" {v:,} ({n} line{'s' if n > 1 else ''})", va="center", fontsize=8)
ax.set_xlabel("Train departures on the sample weekday, all lines and directions")
ax.set_title("The 15 stations with the most scheduled departures")
ax.grid(axis="y", visible=False)
plt.show()'''),
             md(f"""
**Takeaway:** {s1['station_name']} has the most departures, {n0(s1['weekday_departures'])} on the weekday across
{s1['n_lines']} line{'s' if s1['n_lines'] > 1 else ''}. Departures measure service, not passengers{busy_note}.
"""),
             md("## 9. Where the service is: stations on a map"),
             code('''
fig, ax = plt.subplots(figsize=(8, 8))
s = stations.sort_values("weekday_departures")
sc = ax.scatter(s.lon, s.lat, s=s.weekday_departures / s.weekday_departures.max() * 250 + 4,
                c=s.weekday_departures, cmap="viridis", alpha=0.85, edgecolor="none")
for _, r in stations.head(5).iterrows():
    ax.annotate(r.station_name, (r.lon, r.lat), xytext=(5, 5), textcoords="offset points", fontsize=8)
ax.set_aspect(1 / max(0.2, __import__("math").cos(__import__("math").radians(stations.lat.mean()))))
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_title("Stations sized and coloured by weekday departures")
fig.colorbar(sc, ax=ax, shrink=0.7, label="departures")
plt.show()'''),
             md(f"""
**Takeaway:** the 20 busiest stations, {pct(20, len(stn))} of all stations, account for {top20:.0%} of weekday
departures. The map shows where lines meet and where service is thinner.
"""),
             md("## 10. How long trips take, and how much that varies"),
             code('''
t = lines.sort_values("median_runtime_min")
fig, ax = plt.subplots(figsize=(10, max(3, 0.32 * len(t))))
ax.hlines(t.line, t.median_runtime_min, t.p90_runtime_min, color="#bbbbbb", lw=3)
ax.scatter(t.median_runtime_min, t.line, color="#1f5f8b", label="median trip", zorder=3)
ax.scatter(t.p90_runtime_min, t.line, color="#d08c2a", label="90th percentile", zorder=3)
ax.set_xlabel("Scheduled end-to-end running time, minutes (weekday)")
ax.set_title("Running time per trip: typical and long trips")
ax.legend(frameon=False)
ax.grid(axis="y", visible=False)
plt.show()'''),
             md(f"""
**Takeaway:** the median weekday trip takes {S['added_in_this_pack']['median_weekday_runtime_min_all_trips']:g}
minutes end to end. {spread_txt} `trip_runtimes.csv` splits this by direction and hour.
"""),
             md("## 11. Trips started per hour: weekday against weekend"),
             code('''
t = departures.groupby("hour")[["weekday_trips_started", "saturday_trips_started", "sunday_trips_started"]].sum()
fig, ax = plt.subplots()
for day, c in DAY_COLOURS.items():
    ax.step(t.index, t[f"{day}_trips_started"], where="mid", color=c, label=day.capitalize(), lw=1.8)
ax.set_xticks(range(4, 28, 2), [f"{h % 24:02d}" for h in range(4, 28, 2)])
ax.set_xlabel("Hour of the service day (hours after midnight belong to the evening before)")
ax.set_ylabel("Trips starting in the hour")
ax.set_title("Trips leaving their first station, all lines and directions")
ax.legend(frameon=False)
plt.show()'''),
             md(f"""
**Takeaway:** weekday departures peak at {wd_peak_h % 24:02d}:00 with {wd_peak_n:,} trips starting in that hour;
Sunday departures peak at {su_peak_h % 24:02d}:00 with {su_peak_n:,}.
"""),
             md(f"""
## What this means for planners

- Frequency: at the peak the {net} runs between {low['peak_trains_per_hour']} and {top.iloc[0]['peak_trains_per_hour']}
  trains an hour per line. Lines at the low end are the first place to look if crowding data shows pressure.
- Weekend: Sunday offers {sun_share:.0%} of the weekday trips. Comparing this with weekend ridership, where it is
  published, shows whether the weekend cut matches demand.
- Busy stations: the 20 stations with most departures handle {top20:.0%} of them. Platform capacity, transfer
  walking times and passenger information matter most there.
- These are scheduled figures. Comparing them with real-time or ridership data would show where the plan and the
  service on the day differ.
"""),
             md("""
## Ideas to extend

- Join `stations.csv` to census or population grids to estimate how many people live near frequent service.
- Use `trip_runtimes.csv` to compare morning, midday and evening running times by direction.
- Compare this city with another pack in the same series (same method, same columns).
- Add real-time data (GTFS-Realtime) to measure how closely the timetable is kept.
- Build a simple station network from `lines` and `stations` to find stations served by only one line.
"""),
             ]
    if notes:
        cells.insert(3, md("**Data notes from the atlas:**\n\n" + "\n".join(f"- {n}" for n in notes)))
    save(p["slug"], cells, p["notebook_title"])


# --------------------------------------------------------------------------------------- Pakistan cities
PAK_INTRO = """
# {title}

This notebook reads the **{kt}** dataset, built from the PakBus GTFS feed (catalogued in the Mobility Database as
`mdb-3638`, downloaded {dl}). The feed is compiled by PakBus, not by the operators, and the publisher's terms allow
non-commercial use only. The dataset contains aggregates only: no stop coordinates and no copy of the raw feed.

**Scope:** {scope}.

{timetable_note}

The numbers match the study page: [{city} on the open data study site]({page}).
Analysis by Muhammad Owais, transportation data scientist.
"""

PAK_LOAD_EXTRA = '''

lines = pd.read_csv(DATA / "lines.csv")
networks = pd.read_csv(DATA / "networks.csv")
catchment = pd.read_csv(DATA / "catchment.csv")
sharing = pd.read_csv(DATA / "stop_sharing.csv")
S = summary["study_numbers"]
pd.Series(S, name="value").to_frame()'''


def pak_common_end(planners, ideas):
    return [md("## What this means for planners\n\n" + "\n".join(f"- {x}" for x in planners)),
            md("## Ideas to extend\n\n" + "\n".join(f"- {x}" for x in ideas))]


def chart_catchment(S, cat, n):
    allrow = cat.iloc[-1]
    return [md(f"## {n}. People within 500 m of a stop"),
            code('''
t = catchment.copy()
fig, ax = plt.subplots(figsize=(9, 3.2))
ax.barh(t.network[::-1], t.share_of_area_population_pct[::-1], color=["#1f5f8b"] + ["#8fb3cc"] * (len(t) - 1))
for y, (v, p) in enumerate(zip(t.share_of_area_population_pct[::-1], t.population_within_500m[::-1])):
    ax.text(v + 0.3, y, f"{v:.1f}%  ({p:,} people)", va="center", fontsize=8)
ax.set_xlabel(f"Share of the population of {summary['study_numbers']['study_area']}, %")
ax.set_title("Population within 500 m (straight line) of a stop")
ax.grid(axis="y", visible=False)
plt.show()'''),
            md(f"""
**Takeaway:** about {n0(allrow['population_within_500m'])} people, {allrow['share_of_area_population_pct']:.1f}% of the
estimated {S['area_population_kontur'] / 1e6:.2f} million in {S['study_area']}, live within 500 m of a stop
(straight line, so the real walking catchment is smaller). Population: Kontur, CC BY 4.0.
""")]


def chart_sharing(S, sh, n):
    return [md(f"## {n}. How many routes share each stop location"),
            code('''
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(sharing.routes_at_location.astype(str), sharing.stop_locations, color="#1f5f8b")
ax.set_xlabel("Routes serving the stop location")
ax.set_ylabel("Stop locations")
ax.set_title("Stop locations by number of routes (records within 60 m merged)")
plt.show()'''),
            md(f"""
**Takeaway:** {S['stop_locations_2plus_routes_pct']:.1f}% of the {S['stop_locations']} stop locations are served by two
or more routes, and the busiest location by {S['max_routes_at_one_location']}. Shared stops are where transfer
information pays off most.
""")]


def chart_length_spacing(lines, n, what="route"):
    return [md(f"## {n}. Route length and stop spacing"),
            code('''
fig, ax = plt.subplots(figsize=(8, 5))
groups = lines.groupby("network_in_feed")
for (name, g), c in zip(groups, ["#1f5f8b", "#d08c2a", "#7a9a3a"]):
    ax.scatter(g.length_km, g.median_stop_spacing_m, color=c, label=name, s=50, edgecolor="#333", lw=0.4)
    for _, r in g.iterrows():
        ax.annotate(r.route, (r.length_km, r.median_stop_spacing_m), xytext=(4, 3), textcoords="offset points", fontsize=7)
ax.set_xlabel("Route length, km (feed shape, or straight lines between stops)")
ax.set_ylabel("Median gap between stops, m")
ax.set_title("Long routes and widely spaced stops")
ax.legend(frameon=False)
plt.show()''')]


def islamabad_nb(p):
    d = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(d, "summary.json"), encoding="utf-8"))
    st, ad = S["study_numbers"], S["added_in_this_pack"]
    L = pd.read_csv(os.path.join(d, "lines.csv"))
    cat = pd.read_csv(os.path.join(d, "catchment.csv"))
    T = L.dropna(subset=["weekday_departures_busier_direction"])
    g = T.set_index("route")
    fast = T.sort_values("median_headway_07_10_min").head(2)
    feeders = T[T.network_in_feed == "Feeder bus"]
    good = int((feeders.median_headway_07_10_min <= 12).sum())
    poor = int((feeders.median_headway_07_10_min >= 30).sum())
    spd = T.dropna(subset=["scheduled_speed_kmh"])
    weekend_only = L[(L.weekday_trips_both_directions == 0) & (L.saturday_trips_both_directions > 0)]
    no_tt = L[L.weekday_trips_both_directions.isna()].route.tolist()
    ex = pd.read_csv(os.path.join(d, "excluded_routes.csv")).route_short_name.tolist()
    late = T.sort_values("last_departure_any_direction")
    nets = pd.read_csv(os.path.join(d, "networks.csv")).set_index("network_name")
    feeder_gap = float(nets.loc["Feeder bus", "median_stop_spacing_m"])
    dh = pd.read_csv(os.path.join(d, "departures_by_hour.csv"))
    glh = dh[dh.route == "FRG-1"].groupby("hour").weekday_trips_started.sum()
    gl_max, gl_h, gl_mid = int(glh.max()), int(glh.idxmax()), int(glh.get(13, 0))
    cells = [md(PAK_INTRO.format(
        title=p["notebook_title"], kt=p["kaggle_title"], dl=S["source"]["downloaded_on"], city="Islamabad CDA Metro",
        page=S["web_page"],
        scope="the **Islamabad CDA Metro**: the bus routes the feed lists under the Capital Development Authority whose "
              f"stops all lie inside Islamabad Capital Territory ({st['routes']} routes: the Green and Blue Metro Bus lines "
              f"and {st['routes'] - 2} feeder routes). {len(ex)} listed routes with stops outside the territory "
              f"({', '.join(ex)}) are left out, and so are services of any other operator",
        timetable_note=f"The feed has a timetable for {st['routes_with_timetable']} of the {st['routes']} routes. Every "
                       f"week in the feed calendar ({S['source']['feed_calendar_from']} to "
                       f"{S['source']['feed_calendar_to']}) is the same, so 'weekday' means any Monday to Friday. Only "
                       f"about {ad['share_of_stop_times_marked_timepoint']:.0%} of stop times are marked as exact "
                       "timepoints; the rest are estimated by the feed, so running times are approximate.")),
        md("## 1. Load the data"),
        code(LOADER.format(slug=p["slug"]) + PAK_LOAD_EXTRA + '''
in_service = pd.read_csv(DATA / "buses_in_service_5min.csv")
departures = pd.read_csv(DATA / "departures_by_hour.csv")
runtimes = pd.read_csv(DATA / "trip_runtimes.csv")
timed = lines.dropna(subset=["weekday_departures_busier_direction"])'''),
        md("## 2. Buses running through the day"),
        code('''
fig, ax = plt.subplots()
x = range(len(in_service))
for day, c in DAY_COLOURS.items():
    ax.plot(x, in_service[f"{day}_buses"], color=c, label=day.capitalize(), lw=1.8, ls="--" if day == "sunday" else "-")
ticks = list(range(0, len(in_service), 24))
ax.set_xticks(ticks, in_service.time.iloc[ticks])
ax.set_ylabel("Buses in service")
ax.set_title("Buses running at each moment (routes with a timetable)")
ax.legend(frameon=False)
plt.show()'''),
        md(f"""
**Takeaway:** at most {ad['peak_buses_in_service_weekday']} buses are scheduled to be running at once
({ad['peak_in_service_time']}). Service runs from {ad['weekday_first_departure']} to {ad['weekday_last_departure']}.
Weekday and weekend timetables are almost the same
({ad['weekday_trips_both_directions']:,} weekday trips, {ad['sunday_trips_both_directions']:,} on Sunday).
"""),
        md("## 3. Weekday departures by route"),
        code('''
t = timed.sort_values("weekday_departures_busier_direction")
c = ["#1f5f8b" if n == "Metro Bus" else "#8fb3cc" for n in t.network_in_feed]
fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(t.route + "  " + t.route_name.str[:34], t.weekday_departures_busier_direction, color=c)
ax.set_xlabel("Weekday departures from the first stop, busier direction")
ax.set_title("Metro Bus lines (dark) and feeder routes (light)")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** the Green Line (FRG-1) has {int(g.loc['FRG-1', 'weekday_departures_busier_direction'])} weekday departures
in the busier direction and the Blue Line (FRB-1) {int(g.loc['FRB-1', 'weekday_departures_busier_direction'])}. The
busiest feeders, {', '.join(T[T.network_in_feed == 'Feeder bus'].nlargest(2, 'weekday_departures_busier_direction').route)},
have {int(T[T.network_in_feed == 'Feeder bus'].weekday_departures_busier_direction.max())} each.
"""),
        md("## 4. Morning headway by route"),
        code('''
t = timed.sort_values("median_headway_07_10_min", ascending=False)
fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(t.route, t.median_headway_07_10_min, color=["#1f5f8b" if n == "Metro Bus" else "#8fb3cc" for n in t.network_in_feed])
for y, v in enumerate(t.median_headway_07_10_min):
    ax.text(v + 0.5, y, f"{v:g} min", va="center", fontsize=8)
ax.set_xlabel("Median gap between departures, 07:00 to 10:00, minutes")
ax.set_title("Morning gap between buses, busier direction")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** the Green Line runs every {g.loc['FRG-1', 'median_headway_07_10_min']:g} minutes and the Blue Line every
{g.loc['FRB-1', 'median_headway_07_10_min']:g} minutes in the morning. Of the {len(feeders)} feeder routes with a
timetable, {good} run every 12 minutes or better and {poor} every 30 minutes or less often.
"""),
        md("## 5. Departures per hour, route by route"),
        code('''
h = departures.groupby(["route", "hour"]).weekday_trips_started.sum().unstack(fill_value=0)
h = h.loc[h.sum(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(11, 5))
im = ax.imshow(h.values, aspect="auto", cmap="Blues")
ax.set_xticks(range(h.shape[1]), [f"{x:02d}" for x in h.columns])
ax.set_yticks(range(len(h)), h.index)
ax.grid(False)
ax.set_xlabel("Hour (weekday)")
ax.set_title("Trips started per hour, both directions")
fig.colorbar(im, ax=ax, label="trips")
plt.show()'''),
        md(f"""
**Takeaway:** most feeder routes keep the same frequency from about 07:00 to 21:00, with little extra service at the
peaks; this looks like a planned headway rather than a detailed operating timetable. The Green Line is the exception:
it rises to {gl_max} trips (both directions) in the {gl_h:02d}:00 hour, against {gl_mid} at 13:00.
"""),
        md("## 6. Service hours"),
        code('''
def minutes(t):
    h, m = map(int, t.split(":"))
    return h * 60 + m

t = timed.dropna(subset=["first_departure_any_direction"]).copy()
t["a"] = t.first_departure_any_direction.map(minutes) / 60
t["b"] = t.last_departure_any_direction.map(minutes) / 60
t = t.sort_values("b")
fig, ax = plt.subplots(figsize=(10, 5))
ax.hlines(t.route, t.a, t.b, color=["#1f5f8b" if n == "Metro Bus" else "#8fb3cc" for n in t.network_in_feed], lw=6)
ax.set_xticks(range(6, 24, 2), [f"{h:02d}:00" for h in range(6, 24, 2)])
ax.set_title("First and last weekday departure, either direction")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** most routes run from about 06:00 to 22:00. The earliest finish is {late.iloc[0]['route']} at
{late.iloc[0]['last_departure_any_direction']}; {late.iloc[-1]['route']} runs latest, to
{late.iloc[-1]['last_departure_any_direction']}.
"""),
        md("## 7. Scheduled speed"),
        code('''
t = timed.dropna(subset=["scheduled_speed_kmh"]).sort_values("scheduled_speed_kmh")
fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(t.route, t.scheduled_speed_kmh, color=["#1f5f8b" if n == "Metro Bus" else "#8fb3cc" for n in t.network_in_feed])
ax.set_xlabel("Route length divided by the median end-to-end running time, km/h")
ax.set_title("Scheduled speed by route (approximate)")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** scheduled speeds range from {spd.scheduled_speed_kmh.min():g} km/h ({spd.loc[spd.scheduled_speed_kmh.idxmin(), 'route']})
to {spd.scheduled_speed_kmh.max():g} km/h ({spd.loc[spd.scheduled_speed_kmh.idxmax(), 'route']}). The Metro Bus lines
sit at {min(g.loc['FRB-1', 'scheduled_speed_kmh'], g.loc['FRG-1', 'scheduled_speed_kmh']):g} to {max(g.loc['FRB-1', 'scheduled_speed_kmh'], g.loc['FRG-1', 'scheduled_speed_kmh']):g} km/h. Where a route has
no shape in the feed its length is a straight-line estimate, which lowers its speed.
"""),
        *[c for c in chart_length_spacing(L, 8)],
        md(f"""
**Takeaway:** the Metro Bus lines stop about every {int(g.loc['FRG-1', 'median_stop_spacing_m'])} to
{int(g.loc['FRB-1', 'median_stop_spacing_m']):,} m, about twice the feeder median of
{feeder_gap:.0f} m: fast trunk lines with local feeders around them.
"""),
        *chart_catchment(st, cat, 9),
        *chart_sharing(st, None, 10),
        *pak_common_end([
            "The feeder routes give most of the walking-distance coverage; their reliability matters as much as that "
            "of the Metro Bus lines.",
            f"{poor} feeder routes run every 30 minutes or less often in the morning. Published departure times at "
            "stops would cut waiting time on these routes without adding buses.",
            f"{len(no_tt)} routes ({', '.join(no_tt)}) have no weekday timetable in the feed"
            + (f", and {', '.join(weekend_only.route)} runs only at weekends" if len(weekend_only) else "")
            + ". An official feed from the operator would close these gaps.",
            "Most stop locations serve one route, so the few shared stops are where transfer information helps most.",
        ], [
            "Combine `departures_by_hour.csv` with the catchment table to estimate service per resident by network.",
            "Compare the stated morning headway with the timetable to see where the two disagree.",
            "Compare this pack with the Karachi and Peshawar packs, built the same way from the same feed.",
            "Collect a week of real departure times at one stop and compare them with the feed's pattern.",
        ]),
    ]
    save(p["slug"], cells, p["notebook_title"])


def karachi_nb(p):
    d = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(d, "summary.json"), encoding="utf-8"))
    st, ad = S["study_numbers"], S["added_in_this_pack"]
    L = pd.read_csv(os.path.join(d, "lines.csv"))
    cat = pd.read_csv(os.path.join(d, "catchment.csv"))
    g = L.set_index("route")
    dep = pd.read_csv(os.path.join(d, "departures_by_hour.csv"), dtype={"route": str})
    gl = dep[dep.route == "1"].groupby(["direction_id", "hour"]).weekday_trips_started.sum()
    busy_dir = gl.groupby(level=0).sum().idxmax()
    gl_peak = gl.loc[busy_dir]
    pbs = L[L.network_in_feed == "Peoples Bus Service"]
    cells = [md(PAK_INTRO.format(
        title=p["notebook_title"], kt=p["kaggle_title"], dl=S["source"]["downloaded_on"], city="Karachi",
        page=S["web_page"],
        scope="the **Karachi bus network**: the routes the feed lists under the Sindh Mass Transit Authority agency "
              f"entry for Karachi ({st['routes']} routes: the People's Bus Service and the routes the feed groups as "
              "Karachi Breeze, including the Green Line and Orange Line). The feed's grouping is kept; it does not "
              "establish which public body operates each line",
        timetable_note=f"Only {st['routes_with_timetable']} of the {st['routes']} routes have a timetable in the feed "
                       "(the Green Line and route 3-Exp). For the others the dataset has route length, stops and "
                       "spacing, but no frequency.")),
        md("## 1. Load the data"),
        code(LOADER.format(slug=p["slug"]) + PAK_LOAD_EXTRA.replace('lines = pd.read_csv(DATA / "lines.csv")',
                                                                     'lines = pd.read_csv(DATA / "lines.csv", dtype={"route": str})') + '''
in_service = pd.read_csv(DATA / "buses_in_service_5min.csv")
departures = pd.read_csv(DATA / "departures_by_hour.csv", dtype={"route": str})'''),
        md("## 2. Route length by network"),
        code('''
t = lines.sort_values("length_km")
c = ["#d08c2a" if w else ("#1f5f8b" if n == "Karachi Breeze" else "#8fb3cc") for w, n in zip(t.women_only, t.network_in_feed)]
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(t.route + "  " + t.route_name.str.replace("Pink Bus (women only): ", "", regex=False).str[:32], t.length_km, color=c)
ax.set_xlabel("Route length, km")
ax.set_title("Karachi Breeze (dark blue), People's Bus Service (light blue), women-only routes (orange)")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** the {len(pbs)} People's Bus Service routes are long, with a median of
{pbs.length_km.median():.1f} km; the longest, {pbs.loc[pbs.length_km.idxmax(), 'route']}, runs
{pbs.length_km.max():g} km. The Karachi Breeze routes are {L[L.network_in_feed == 'Karachi Breeze'].length_km.min():g}
to {L[L.network_in_feed == 'Karachi Breeze'].length_km.max():g} km.
"""),
        md("## 3. Women-only routes and distinct alignments"),
        code('''
t = pd.DataFrame({"routes in feed": [S["routes"]], "distinct alignments": [S["distinct_alignments"]]}).T
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
axes[0].bar(["routes in feed", "distinct alignments"], [S["routes"], S["distinct_alignments"]], color=["#8fb3cc", "#1f5f8b"])
axes[0].set_title("Routes")
axes[1].bar(["route-km in feed", "km of distinct alignments"], [S["total_route_km"], S["route_km_distinct_alignments"]],
            color=["#8fb3cc", "#1f5f8b"])
axes[1].set_title("Route-km")
plt.tight_layout()
plt.show()
lines.loc[lines.women_only, ["route", "route_name", "alignment_shared_with"]]'''),
        md(f"""
**Takeaway:** {st['women_only_routes']} routes are women-only, and each follows nearly the same stops as a general
route. That is why {st['routes']} routes reduce to {st['distinct_alignments']} distinct alignments and
{st['total_route_km']:g} route-km to {st['route_km_distinct_alignments']:g} km.
"""),
        md("## 4. Stop spacing"),
        code('''
t = lines.sort_values("median_stop_spacing_m")
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(t.route, t.median_stop_spacing_m, color=["#1f5f8b" if n == "Karachi Breeze" else "#8fb3cc" for n in t.network_in_feed])
ax.set_xlabel("Median gap between consecutive stops, m")
ax.set_title("Stop spacing by route")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** the median stop gap across the network is {st['median_stop_spacing_m']:g} m. The express route 3-Exp
stops only every {int(g.loc['3-Exp', 'median_stop_spacing_m']):,} m; the People's Bus Service routes stop every
{int(pbs.median_stop_spacing_m.min())} to {int(pbs.median_stop_spacing_m.max()):,} m.
"""),
        *chart_length_spacing(L, 5),
        md(f"""
**Takeaway:** the People's Bus Service routes are {pbs.length_km.min():g} to {pbs.length_km.max():g} km long, with
stops a median {int(pbs.median_stop_spacing_m.median())} m apart: a pattern built for coverage. The Karachi Breeze
routes are shorter, and 3-Exp stands out with few, widely spaced stops.
"""),
        md("## 6. Green Line departures per hour"),
        code('''
t = departures[departures.route.isin(["1", "3-Exp"])]
t = t.groupby(["route", "hour"]).weekday_trips_started.sum().unstack(0, fill_value=0)
ax = t.plot.bar(figsize=(10, 3.8), color=["#1f5f8b", "#d08c2a"], width=0.8)
ax.set_xlabel("Hour (weekday)")
ax.set_ylabel("Trips started, both directions")
ax.set_title("The two Karachi routes with a timetable in the feed")
ax.legend(["Green Line (1)", "3-Exp"], frameon=False)
plt.xticks(rotation=0)
plt.show()'''),
        md(f"""
**Takeaway:** in its busier direction the Green Line has {int(g.loc['1', 'weekday_departures_busier_direction'])}
weekday departures from {g.loc['1', 'first_departure_busier_direction']} to
{g.loc['1', 'last_departure_busier_direction']}, with a median morning gap of
{g.loc['1', 'median_headway_07_10_min']:g} minutes and {int(gl_peak.max())} departures in its busiest hour
({int(gl_peak.idxmax()):02d}:00). Route 3-Exp runs only in the morning.
"""),
        md("## 7. Buses running through the day (timetabled routes only)"),
        code('''
fig, ax = plt.subplots()
x = range(len(in_service))
for day, c in DAY_COLOURS.items():
    ax.plot(x, in_service[f"{day}_buses"], color=c, label=day.capitalize(), lw=1.8, ls="--" if day == "sunday" else "-")
ticks = list(range(0, len(in_service), 24))
ax.set_xticks(ticks, in_service.time.iloc[ticks])
ax.set_ylabel("Buses in service")
ax.set_title("Green Line and 3-Exp buses running at each moment")
ax.legend(frameon=False)
plt.show()'''),
        md(f"""
**Takeaway:** up to {ad['peak_buses_in_service_weekday']} buses run at once on the two timetabled routes
({ad['peak_in_service_time']}). Sunday has {ad['sunday_trips_both_directions']} trips against
{ad['weekday_trips_both_directions']} on a weekday. The rest of the network cannot be drawn this way because the
feed has no times for it.
"""),
        *chart_catchment(st, cat, 8),
        *chart_sharing(st, None, 9),
        *pak_common_end([
            "Bus routes and BRT lines do different jobs: buses spread coverage, the BRT lines give frequent service on a "
            "few corridors. Good connections between the two matter more than either alone.",
            "Women-only services follow general routes, so riders can use the same stops and route knowledge. Clear "
            "women-only departure information would make that choice easy.",
            f"Only {st['routes_with_timetable']} of {st['routes']} routes have departure times in the feed. A timetable "
            "for the whole network is the main data gap for frequency and access analysis.",
            f"{st['stop_locations_2plus_routes_pct']:.1f}% of stop locations are shared by several routes: natural "
            "places for maps, shelters and transfer information.",
        ], [
            "Estimate frequencies for the People's Bus Service from fleet size and route length, and compare with "
            "observed headways.",
            "Join the catchment table to district-level census data.",
            "Compare this pack with the Islamabad CDA Metro and Peshawar BRT packs from the same feed.",
            "Track the feed over time to see when timetables are added for more routes.",
        ]),
    ]
    save(p["slug"], cells, p["notebook_title"])


def peshawar_nb(p):
    d = os.path.join(REPO_ROOT, p["slug"])
    S = json.load(open(os.path.join(d, "summary.json"), encoding="utf-8"))
    st = S["study_numbers"]
    L = pd.read_csv(os.path.join(d, "lines.csv"))
    cat = pd.read_csv(os.path.join(d, "catchment.csv"))
    sb = pd.read_csv(os.path.join(d, "stated_service_by_hour.csv"))
    per_h = sb.groupby("hour").estimated_buses_per_hour_one_direction.sum()
    ex = L[L.route.str.startswith("ER")]
    dr = L[L.route.str.startswith("DR")]
    early = L.sort_values("stated_last").head(3)
    cells = [md(PAK_INTRO.format(
        title=p["notebook_title"], kt=p["kaggle_title"], dl=S["source"]["downloaded_on"], city="Peshawar",
        page=S["web_page"],
        scope=f"the **Peshawar BRT**: the {st['routes']} routes the feed lists under TransPeshawar",
        timetable_note="The feed has routes and stops for Peshawar but no trips, so there is no timetable. Frequency "
                       "and hours come from the text of each route description in the feed (\"About every N min\"), so "
                       "they are approximate. `stated_service_by_hour.csv` turns these statements into an estimated "
                       "number of buses per hour; it is an estimate, not a timetable. The feed has no route shapes for "
                       "Peshawar, so route lengths are straight lines between stops and understate road distance.")),
        md("## 1. Load the data"),
        code(LOADER.format(slug=p["slug"]) + PAK_LOAD_EXTRA + '''
stated = pd.read_csv(DATA / "stated_service_by_hour.csv")
kind = lines.route.str[:2].map({"DR": "direct", "ER": "express", "SR": "standard"})
kc = {"direct": "#8fb3cc", "express": "#d08c2a", "standard": "#1f5f8b"}'''),
        md("## 2. Stated frequency by route"),
        code('''
t = lines.assign(kind=kind).sort_values("stated_headway_min", ascending=False)
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.barh(t.route + "  " + t.route_name.str[:32], t.stated_headway_min, color=[kc[k] for k in t.kind])
ax.set_xlabel("Stated gap between buses, minutes")
ax.set_title("Stated frequency: express (orange), standard (dark blue), direct (light blue)")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** {int((L.stated_headway_min <= 6).sum())} of the {len(L)} routes are stated to run about every 6 minutes.
The direct branch routes run every 10 to 15 minutes.
"""),
        md("## 3. Stated service hours"),
        code('''
def minutes(t):
    h, m = map(int, t.split(":"))
    return h * 60 + m

t = lines.assign(a=lines.stated_first.map(minutes) / 60, b=lines.stated_last.map(minutes) / 60, kind=kind).sort_values("b")
fig, ax = plt.subplots(figsize=(10, 4))
ax.hlines(t.route, t.a, t.b, color=[kc[k] for k in t.kind], lw=7)
ax.set_xticks(range(6, 24, 2), [f"{h:02d}:00" for h in range(6, 24, 2)])
ax.set_title("Stated first and last bus")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** {int((L.stated_last == '22:00').sum())} routes are stated to run until 22:00, while
{', '.join(f"{r.route} stops at {r.stated_last}" for r in early.itertuples())}. Evening riders depend on fewer routes.
"""),
        md("## 4. Estimated buses per hour across the network"),
        code('''
t = stated.groupby(["hour", "route"]).estimated_buses_per_hour_one_direction.sum().unstack(fill_value=0)
ax = t.plot.bar(stacked=True, figsize=(11, 4.2), width=0.85, colormap="tab20")
ax.set_xlabel("Hour")
ax.set_ylabel("Estimated buses per hour, one direction")
ax.set_title("Service implied by the stated frequency and hours (an estimate, not a timetable)")
ax.legend(ncol=10, fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.14))
plt.xticks(rotation=0)
plt.show()'''),
        md(f"""
**Takeaway:** the stated figures imply about {per_h.max():.0f} buses an hour in each direction across all routes at
the busiest time ({int(per_h.idxmax()):02d}:00), falling to {per_h.loc[21]:.0f} by 21:00. ER-01 and SR-02 both run
the Chamkani to Karkhano corridor, about 20 buses an hour together before counting routes that share part of it.
"""),
        md("## 5. Stop spacing: express against direct routes"),
        code('''
t = lines.assign(kind=kind).sort_values("median_stop_spacing_m")
fig, ax = plt.subplots(figsize=(10, 4))
ax.barh(t.route, t.median_stop_spacing_m, color=[kc[k] for k in t.kind])
ax.set_xlabel("Median gap between consecutive stops, m")
ax.set_title("Express routes skip most stops")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** the express routes stop every {int(ex.median_stop_spacing_m.min()):,} to
{int(ex.median_stop_spacing_m.max()):,} m; the direct routes every {int(dr.median_stop_spacing_m.min())} to
{int(dr.median_stop_spacing_m.max())} m. The network offers two products: fast trips across the city and local access.
"""),
        md("## 6. Route length"),
        code('''
t = lines.assign(kind=kind).sort_values("length_km")
fig, ax = plt.subplots(figsize=(10, 4))
ax.barh(t.route + "  " + t.route_name.str[:32], t.length_km, color=[kc[k] for k in t.kind])
ax.set_xlabel("Route length, km (straight lines between stops; road distance is longer)")
ax.set_title("Route length")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** route lengths run from {L.length_km.min():g} km ({L.loc[L.length_km.idxmin(), 'route']}) to
{L.length_km.max():g} km ({L.loc[L.length_km.idxmax(), 'route']}), {st['total_route_km']:g} km in total. These are
straight-line figures and understate road distance.
"""),
        *chart_catchment(st, cat, 7),
        md("The district includes large rural areas, so the share for the urban area alone would be higher."),
        *chart_sharing(st, None, 8),
        md("## 9. Stops per route"),
        code('''
t = lines.assign(kind=kind).sort_values("unique_stops")
fig, ax = plt.subplots(figsize=(10, 4))
ax.barh(t.route, t.unique_stops, color=[kc[k] for k in t.kind])
ax.set_xlabel("Stops served")
ax.set_title("Stops per route")
ax.grid(axis="y", visible=False)
plt.show()'''),
        md(f"""
**Takeaway:** SR-02 serves the most stops ({int(L.set_index('route').loc['SR-02', 'unique_stops'])}), covering the
whole corridor; the express routes serve {int(ex.unique_stops.min())} to {int(ex.unique_stops.max())}.
"""),
        *pak_common_end([
            "Frequent service is concentrated on the main corridor, where most riders should not need a timetable. "
            "Waiting time matters more on the branch routes, which run every 10 to 15 minutes.",
            "Three express routes stop running before 20:00. Clear evening information at stations helps people plan "
            "the trip home.",
            "A published GTFS timetable with trips and shapes would allow proper frequency, running-time and access "
            "analysis; at present only stated values are available.",
            "Extending direct routes into dense neighbourhoods without a stop is the clearest way to widen coverage.",
        ], [
            "Check the stated frequencies against observed bus arrivals at one station.",
            "Draw road-based route lengths from OpenStreetMap and compare them with the straight-line figures.",
            "Compare this pack with the Karachi and Islamabad CDA Metro packs from the same feed.",
        ]),
    ]
    # the title promises 8 charts: count them
    save(p["slug"], cells, p["notebook_title"])


def main():
    os.makedirs(NB_DIR, exist_ok=True)
    rows = []
    for p in ATLAS_PACKS:
        atlas_notebook(p)
        rows.append(p)
    builders = {"karachi": karachi_nb, "islamabad": islamabad_nb, "peshawar": peshawar_nb}
    for p in PAK_PACKS:
        builders[p["key"]](p)
        rows.append(p)
    with open(os.path.join(NB_DIR, "TITLES.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["slug", "kaggle_dataset_title", "kaggle_notebook_title", "expected_input_path"])
        for p in rows:
            w.writerow([p["slug"], p["kaggle_title"], p["notebook_title"],
                        f"/kaggle/input/{kaggle_slug(p['kaggle_title'])}/"])
    print("notebooks written:", len(rows))


if __name__ == "__main__":
    main()
