"""Build the data packs for the eight World Metro Atlas cities.

The metrics come from the atlas method (src/atlas_method, copied from the World Metro Atlas
repository), run on the same raw feed and the same sample days, so every headline number in
summary.json matches the atlas city page. This script then adds station, hourly and running-time
tables computed from the same trips.

Usage:  py -3 src/build_atlas_packs.py [pack-slug ...]
Raw feeds are read from WMA_DATA (default D:\\portfolio-data\\world-metro-atlas\\raw).
"""
import csv
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "atlas_method"))

import metrics  # noqa: E402
from config import RAW_DIR, load_cities  # noqa: E402

from packs import ATLAS_PACKS, REPO_ROOT, write_json  # noqa: E402
from charts_pack import overview_png  # noqa: E402

ATLAS_OUTPUT = os.environ.get("WMA_OUTPUT", r"D:\portfolio\world-metro-atlas\output")
DAYS = ["weekday", "saturday", "sunday"]


def natural_key(v):
    """Sort '3' before '11' and 'U2' before 'U10'."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(v))]


def service_hour(sec):
    """Hour on a 03:00-27:59 service clock: 24 means 00:00-00:59 after midnight."""
    h = (metrics.service_clock(sec) // 3600).astype(int)
    return np.where(h > 27, h - 24, h)


def feed_row(feed_id):
    with open(os.path.join(ATLAS_OUTPUT, "feeds.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["feed_id"] == feed_id:
                return r
    raise KeyError(feed_id)


def build(pack):
    cities = {c["slug"]: c for c in load_cities(os.path.join(HERE, "atlas_method", "cities.csv"))}
    city = cities[pack["atlas_slug"]]
    out = os.path.join(REPO_ROOT, pack["slug"])
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(REPO_ROOT, ".work", pack["slug"])
    summary, lines, hourly, profile = metrics.analyse(city, os.path.join(RAW_DIR, city["feed_id"] + ".zip"), tmp)
    L = metrics.LAST

    # ---- check against the published atlas numbers
    with open(os.path.join(ATLAS_OUTPUT, "cities", pack["atlas_slug"], "summary.json"), encoding="utf-8") as f:
        published = json.load(f)
    diff = {k: (published[k], summary.get(k)) for k in published
            if k != "quality_notes" and json.dumps(published[k], default=str) != json.dumps(summary.get(k), default=str)}
    if diff:
        raise SystemExit(f"{pack['slug']}: numbers differ from the atlas output: {diff}")

    st, trip, ids, sname, scoord = L["st"], L["trip"], L["day_trip_ids"], L["sname"], L["scoord"]
    tinfo, routes = L["tinfo"], L["routes"]

    # ---- direction labels (feed direction_id, named after the most common last station)
    trip = trip.copy()
    trip["dir"] = tinfo["direction_id"].reindex(trip.index).fillna("na").astype(str)
    last_station = st.groupby("trip_id")["station"].last()
    trip["last_station"] = last_station.reindex(trip.index).map(lambda s: sname.get(s, s))
    lab = (trip.groupby(["line", "dir"])["last_station"].agg(lambda s: s.value_counts().index[0]))
    trip["direction"] = [("towards " + lab[(l, d)]) if d != "na" else "both directions"
                         for l, d in zip(trip["line"], trip["dir"])]
    trip["start_hour"] = service_hour(trip["start"].values)
    trip["run_min"] = trip["dur_h"] * 60

    # ---- lines.csv: the atlas table, plus running time
    wd = trip[trip.index.isin(ids["weekday"])]
    rt = wd.groupby("line")["run_min"].agg(median_runtime_min="median",
                                           p90_runtime_min=lambda s: s.quantile(0.9))
    lines_out = lines.merge(rt.round(1), left_on="line", right_index=True, how="left")
    lines_out.insert(0, "city", summary["city"])
    lines_out.to_csv(os.path.join(out, "lines.csv"), index=False)

    # ---- departures_by_hour.csv: trips starting per line, direction, service hour and day type
    rows = []
    for k in DAYS:
        d = trip[trip.index.isin(ids[k])]
        g = d.groupby(["line", "dir", "direction", "start_hour"]).size()
        for (l, di, dn, h), v in g.items():
            rows.append({"line": l, "direction_id": di, "direction": dn, "hour": int(h), "day_type": k,
                         "trips_started": int(v)})
    dep = pd.DataFrame(rows)
    dep = dep.pivot_table(index=["line", "direction_id", "direction", "hour"], columns="day_type",
                          values="trips_started", fill_value=0).reset_index()
    for k in DAYS:
        if k not in dep:
            dep[k] = 0
    dep = dep[["line", "direction_id", "direction", "hour"] + DAYS]
    dep[DAYS] = dep[DAYS].astype(int)
    dep.columns = ["line", "direction_id", "direction", "hour"] + [f"{k}_trips_started" for k in DAYS]
    dep.sort_values(["line", "direction_id", "hour"]).to_csv(os.path.join(out, "departures_by_hour.csv"), index=False)

    # ---- peak_point_departures_by_hour.csv: the atlas count point of each line, all three days
    st2 = st.copy()
    st2["next_station"] = st2.groupby("trip_id")["station"].shift(-1)
    st2 = st2[st2["next_station"].notna()].dropna(subset=["dep"])
    st2["clock_hour"] = (st2["dep"] // 3600).astype(int) % 24
    st2["svc_hour"] = service_hour(st2["dep"].values)
    deps_wd = L["deps"]
    prow = []
    for line, d in deps_wd.groupby("line"):
        key = d.groupby(["station", "next_station"]).size().idxmax()
        here = st2[(st2["line"] == line) & (st2["station"] == key[0]) & (st2["next_station"] == key[1])]
        for k in DAYS:
            c = here[here["trip_id"].isin(ids[k])].groupby("clock_hour").size().reindex(range(24), fill_value=0)
            for h, v in c.items():
                prow.append({"line": line, "count_point": sname.get(key[0], key[0]),
                             "count_direction": "towards " + str(sname.get(key[1], key[1])),
                             "clock_hour": h, "day_type": k, "departures": int(v)})
    pp = pd.DataFrame(prow).pivot_table(index=["line", "count_point", "count_direction", "clock_hour"],
                                        columns="day_type", values="departures", fill_value=0).reset_index()
    pp = pp[["line", "count_point", "count_direction", "clock_hour"] + DAYS]
    pp[DAYS] = pp[DAYS].astype(int)
    pp.columns = ["line", "count_point", "count_direction", "clock_hour"] + [f"{k}_departures" for k in DAYS]
    # consistency check with the atlas hourly table (weekday)
    chk = pp.merge(hourly, left_on=["line", "clock_hour"], right_on=["line", "hour"])
    assert (chk["weekday_departures"] == chk["departures"]).all(), "count point table differs from the atlas"
    pp.to_csv(os.path.join(out, "peak_point_departures_by_hour.csv"), index=False)

    # ---- trains_in_service_5min.csv
    prof = profile.rename(columns={"time": "time", "weekday": "weekday_trains",
                                   "saturday": "saturday_trains", "sunday": "sunday_trains"})
    prof.to_csv(os.path.join(out, "trains_in_service_5min.csv"), index=False)

    # ---- trip_runtimes.csv: end-to-end scheduled running time by line, direction and start hour
    rrows = []
    for k in DAYS:
        d = trip[trip.index.isin(ids[k]) & (trip["dur_h"] > 0)]
        g = d.groupby(["line", "dir", "direction", "start_hour"])
        r = g.agg(trips=("run_min", "size"), median_runtime_min=("run_min", "median"),
                  p90_runtime_min=("run_min", lambda s: s.quantile(0.9)),
                  median_trip_km=("km", "median"), median_stops=("n_stops", "median")).reset_index()
        r.insert(4, "day_type", k)
        rrows.append(r)
    rtab = pd.concat(rrows, ignore_index=True).rename(columns={"dir": "direction_id", "start_hour": "hour"})
    rtab["median_speed_kmh"] = (rtab["median_trip_km"] / (rtab["median_runtime_min"] / 60)).round(1)
    for c in ["median_runtime_min", "p90_runtime_min", "median_trip_km"]:
        rtab[c] = rtab[c].round(1)
    rtab["median_stops"] = rtab["median_stops"].round(0).astype(int)
    rtab.to_csv(os.path.join(out, "trip_runtimes.csv"), index=False)

    # ---- stations.csv and station_departures_by_hour.csv (only when the licence allows)
    if pack["stations"]:
        ev = st2.copy()
        ev["day_type"] = None
        srows = []
        hrows = []
        lines_at = st[st["trip_id"].isin(ids["weekday"] | ids["saturday"] | ids["sunday"])] \
            .groupby("station")["line"].agg(lambda s: sorted(set(map(str, s)), key=natural_key))
        base = pd.DataFrame({"station_name": [sname.get(s, s) for s in lines_at.index]}, index=lines_at.index)
        base["lat"] = scoord["lat"].reindex(base.index).round(5)
        base["lon"] = scoord["lon"].reindex(base.index).round(5)
        base["lines"] = lines_at.map(lambda x: "; ".join(x))
        base["n_lines"] = lines_at.map(len)
        for k in DAYS:
            e = ev[ev["trip_id"].isin(ids[k])]
            base[f"{k}_departures"] = e.groupby("station").size().reindex(base.index).fillna(0).astype(int)
            h = e.groupby(["station", "svc_hour"]).size().rename(f"{k}_departures")
            hrows.append(h)
            if k == "weekday":
                hw = h.reset_index()
                top = hw.sort_values(["station", f"{k}_departures", "svc_hour"], ascending=[True, False, True]) \
                    .drop_duplicates("station").set_index("station")
                base["weekday_peak_hour"] = top["svc_hour"].reindex(base.index).map(
                    lambda v: "" if pd.isna(v) else f"{int(v) % 24:02d}:00")
                base["weekday_peak_hour_departures"] = top[f"{k}_departures"].reindex(base.index).fillna(0).astype(int)
        base = base.reset_index().rename(columns={"station": "station_id"})
        base["station_id"] = base["station_id"].astype(str).str.replace("^name:", "name:", regex=True)
        base = base.sort_values("weekday_departures", ascending=False)
        base.to_csv(os.path.join(out, "stations.csv"), index=False)
        sh = pd.concat(hrows, axis=1).fillna(0).astype(int).reset_index()
        sh.columns = ["station_id", "hour"] + [f"{k}_departures" for k in DAYS]
        sh.insert(1, "station_name", sh["station_id"].map(lambda s: sname.get(s, s)))
        sh.sort_values(["station_id", "hour"]).to_csv(os.path.join(out, "station_departures_by_hour.csv"),
                                                      index=False)

    # ---- summary.json
    fr = feed_row(city["feed_id"])
    s = dict(summary)
    s["route_types_in_feed"] = summary["route_types_in_feed"]
    meta = {
        "pack": pack["slug"],
        "network_name": pack["network"],
        "source": {"publisher": fr["publisher"], "feed_id": fr["feed_id"], "download_url": fr["download_url"],
                   "downloaded_utc": fr["downloaded_utc"], "sha256": fr["sha256"],
                   "feed_calendar_from": fr["calendar_from"], "feed_calendar_to": fr["calendar_to"],
                   "licence_in_catalog": fr["licence"]},
        "web_page": f"https://datawithowais.github.io/world-metro-atlas/cities/{pack['atlas_slug']}.html",
        "code": "https://github.com/datawithowais/transit-city-datasets",
        "method": "World Metro Atlas method; see README.md",
        "atlas_numbers": s,
        "added_in_this_pack": {
            "median_weekday_runtime_min_all_trips": round(float(wd["run_min"].median()), 1),
            "busiest_station_weekday": (base.iloc[0]["station_name"] if pack["stations"] else None),
            "busiest_station_weekday_departures": (int(base.iloc[0]["weekday_departures"]) if pack["stations"] else None),
        },
    }
    write_json(os.path.join(out, "summary.json"), meta)
    overview_png(out, pack, summary, lines, profile)
    print(pack["slug"], "ok", summary["lines"], "lines", summary["weekday_trips"], "weekday trips", flush=True)


if __name__ == "__main__":
    want = set(sys.argv[1:])
    for p in ATLAS_PACKS:
        if not want or p["slug"] in want:
            build(p)
