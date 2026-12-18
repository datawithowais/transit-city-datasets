"""Build the data packs for Karachi, Islamabad (CDA Metro) and Peshawar.

The route selection is read from the published study outputs (routes_<city>.csv in
pakistan-transit-open-data/output), so each pack covers exactly the routes on the study pages:
- Karachi: routes listed under the Sindh Mass Transit Authority agency entry for Karachi.
- Islamabad: routes listed under the Capital Development Authority whose stops all lie inside
  Islamabad Capital Territory. No route of any other agency is included.
- Peshawar: Peshawar BRT routes listed under TransPeshawar.
Timetable tables are computed from the PakBus GTFS feed for those route ids only.

The PakBus terms ask for non-commercial use, so the packs hold aggregates only: no stop
coordinates, no stop-level tables and no copy of the raw feed.

Usage:  py -3 src/build_pakistan_packs.py [pack-slug ...]
"""
import io
import json
import os
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from packs import PAK_PACKS, REPO_ROOT, write_json  # noqa: E402

STUDY = os.environ.get("PTOD_REPO", r"D:\portfolio\pakistan-transit-open-data")
RAW = os.environ.get("PTOD_RAW", r"D:\portfolio-data\pakistan\raw")
FEED = os.path.join(RAW, "pakbus", "pakbus.zip")
DAYS = {"weekday": "monday", "saturday": "saturday", "sunday": "sunday"}
DAY_COLOURS = {"weekday": "#1f5f8b", "saturday": "#d08c2a", "sunday": "#7a9a3a"}
INK, GREY = "#222222", "#8a8a8a"


def hhmm(m):
    m = int(round(m))
    return f"{m // 60:02d}:{m % 60:02d}"


def read_feed():
    z = zipfile.ZipFile(FEED)
    r = lambda n: pd.read_csv(io.BytesIO(z.read(n)), dtype={"stop_id": str, "route_id": str, "trip_id": str,
                                                            "service_id": str, "direction_id": str})
    return {n: r(n + ".txt") for n in ["calendar", "trips", "stop_times", "feed_info"]}


def to_min(s):
    p = s.str.split(":", expand=True).astype(int)
    return p[0] * 60 + p[1] + p[2] / 60


def trip_table(feed, route_ids):
    t = feed["trips"][feed["trips"].route_id.isin(route_ids)].copy()
    t["trip_headsign"] = t["trip_headsign"].fillna("unnamed terminal")
    if t.empty:  # Peshawar: the feed has routes and stops but no trips
        cols = ["trip_id", "route_id", "service_id", "direction_id", "trip_headsign", "start_min", "end_min",
                "run_min", "n_stops", "timed_share", "hour"] + list(DAYS)
        return pd.DataFrame(columns=cols)
    st = feed["stop_times"][feed["stop_times"].trip_id.isin(t.trip_id)].sort_values(["trip_id", "stop_sequence"])
    g = st.groupby("trip_id")
    first, last = g.head(1).set_index("trip_id"), g.tail(1).set_index("trip_id")
    t = t.set_index("trip_id")
    t["start_min"] = to_min(first["departure_time"]).reindex(t.index)
    t["end_min"] = to_min(last["arrival_time"]).reindex(t.index)
    t["run_min"] = t["end_min"] - t["start_min"]
    t["n_stops"] = g.size().reindex(t.index)
    t["timed_share"] = (st.assign(tp=st["timepoint"].fillna(0).astype(int)).groupby("trip_id")["tp"].mean()
                        .reindex(t.index))
    cal = feed["calendar"].set_index("service_id")
    for k, col in DAYS.items():
        t[k] = t["service_id"].map(cal[col]).fillna(0).astype(int) == 1
    t["hour"] = (t["start_min"] // 60).astype(int)
    return t.reset_index()


def in_service(t):
    nb = 288
    out = {}
    for k in DAYS:
        d = t[t[k]]
        arr = np.zeros(nb)
        if len(d):
            s = (d["start_min"].values // 5).astype(int)
            e = np.maximum(s + 1, np.ceil(d["end_min"].values / 5).astype(int))
            diff = np.zeros(int(e.max()) + 2)
            np.add.at(diff, s, 1)
            np.add.at(diff, e, -1)
            run = np.cumsum(diff)[:-1]
            for i in range(len(run)):
                arr[i % nb] += run[i]
        out[f"{k}_buses"] = arr.astype(int)
    return pd.DataFrame({"time": [hhmm(i * 5) for i in range(nb)], **out})


def stated_by_hour(routes):
    rows = []
    for _, r in routes.iterrows():
        if pd.isna(r.stated_headway_min):
            continue
        a, b = to_min(pd.Series([r.stated_first + ":00"]))[0], to_min(pd.Series([r.stated_last + ":00"]))[0]
        for h in range(24):
            mins = max(0.0, min(b, (h + 1) * 60) - max(a, h * 60))
            if mins > 0:
                rows.append({"route": r.route_short_name, "route_name": r.route_long_name, "hour": h,
                             "minutes_of_service": round(mins, 1),
                             "stated_headway_min": r.stated_headway_min,
                             "estimated_buses_per_hour_one_direction": round(mins / r.stated_headway_min, 1)})
    return pd.DataFrame(rows)


def build(pack, feed):
    key = pack["key"]
    out = os.path.join(REPO_ROOT, pack["slug"])
    os.makedirs(out, exist_ok=True)
    so = os.path.join(STUDY, "output")
    routes = pd.read_csv(os.path.join(so, f"routes_{key}.csv"), dtype={"route_id": str})
    city_sum = pd.read_csv(os.path.join(so, "city_summary.csv"))
    city_sum = city_sum[city_sum.city.str.lower() == key].iloc[0].to_dict()
    systems = pd.read_csv(os.path.join(so, f"systems_{key}.csv"))
    catch = pd.read_csv(os.path.join(so, f"catchment_{key}.csv"))
    sharing = pd.read_csv(os.path.join(so, f"stop_sharing_{key}.csv"))
    fares = pd.read_csv(os.path.join(so, "fares_in_feed.csv"))
    fares = fares[fares.city.str.lower() == key]
    excluded = pd.read_csv(os.path.join(so, "excluded_routes.csv"))
    excluded = excluded[excluded.city.str.lower() == key]
    sources = pd.read_csv(os.path.join(so, "data_sources.csv")).set_index("source_id")

    t = trip_table(feed, routes.route_id)
    # same rule as the study: weekday = services running on Monday; check the busier-direction counts match
    wd = t[t.weekday]
    if wd.empty:
        busy = pd.DataFrame(columns=["route_id", "direction_id", "n"])
    else:
        busy = wd.groupby(["route_id", "direction_id"]).size().reset_index(name="n") \
            .sort_values("n", ascending=False).drop_duplicates("route_id")
    chk = routes.dropna(subset=["weekday_departures"]).merge(busy, on="route_id")
    assert (chk.weekday_departures.astype(int) == chk.n).all(), "weekday departures differ from the study"
    assert len(chk) == int(city_sum["routes_with_timetable"]), "routes with timetable differ from the study"

    # ---------------------------------------------------------------- lines.csv
    L = routes.drop(columns=["route_id", "alignment_group"]).copy()
    L.insert(0, "city", pack["city"])
    L = L.rename(columns={"route_short_name": "route", "route_long_name": "route_name",
                          "network_name": "network_in_feed", "weekday_departures": "weekday_departures_busier_direction",
                          "first_departure": "first_departure_busier_direction",
                          "last_departure": "last_departure_busier_direction"})
    L["alignment_shared_with"] = routes.groupby("alignment_group").route_short_name.transform(
        lambda s: "; ".join(sorted(s)) if len(s) > 1 else "")
    L["alignment_shared_with"] = ["; ".join(x for x in a.split("; ") if x != r) if a else ""
                                  for a, r in zip(L["alignment_shared_with"], L["route"])]
    extra = []
    for _, r in routes.iterrows():
        d = t[t.route_id == r.route_id]
        e = {"route": r.route_short_name}
        for k in DAYS:
            e[f"{k}_trips_both_directions"] = int(d[k].sum()) if len(d) else np.nan
        w = d[d.weekday]
        if len(w):
            bd = busy.loc[busy.route_id == r.route_id, "direction_id"].iloc[0]
            wb = w[w.direction_id == bd]
            hc = wb.groupby("hour").size()
            e["first_departure_any_direction"] = hhmm(w.start_min.min())
            e["last_departure_any_direction"] = hhmm(w.start_min.max())
            e["peak_buses_per_hour"] = int(hc.max())
            e["peak_hour"] = f"{int(hc.idxmax()):02d}:00"
            e["peak_headway_min"] = round(60 / hc.max(), 1)
            e["median_runtime_min"] = round(float(wb.run_min.median()), 1)
            e["p90_runtime_min"] = round(float(wb.run_min.quantile(0.9)), 1)
            e["scheduled_speed_kmh"] = round(float(r.length_km / (wb.run_min.median() / 60)), 1)
            e["share_of_stop_times_marked_timepoint"] = round(float(w.timed_share.mean()), 2)
        extra.append(e)
    L = L.merge(pd.DataFrame(extra), on="route", how="left")
    L = L.replace("", np.nan).dropna(axis=1, how="all")  # drop columns the feed leaves empty for this city
    L.to_csv(os.path.join(out, "lines.csv"), index=False)

    files = ["lines.csv"]
    profile = None
    if len(t):
        # ------------------------------------------------------------ departures_by_hour.csv
        t2 = t.merge(routes[["route_id", "route_short_name", "route_long_name"]], on="route_id")
        rows = []
        for (rs, di, hs, h), g in t2.groupby(["route_short_name", "direction_id", "trip_headsign", "hour"]):
            rows.append({"route": rs, "direction_id": di, "direction": f"towards {hs}", "hour": h,
                         **{f"{k}_trips_started": int(g[k].sum()) for k in DAYS}})
        dep = pd.DataFrame(rows).sort_values(["route", "direction_id", "hour"])
        dep.to_csv(os.path.join(out, "departures_by_hour.csv"), index=False)
        profile = in_service(t)
        profile.to_csv(os.path.join(out, "buses_in_service_5min.csv"), index=False)
        rr = []
        for k in DAYS:
            d = t2[t2[k]]
            g = d.groupby(["route_short_name", "direction_id", "trip_headsign", "hour"]).run_min
            r = g.agg(trips="size", median_runtime_min="median",
                      p90_runtime_min=lambda s: s.quantile(0.9)).reset_index()
            r.insert(4, "day_type", k)
            rr.append(r)
        rt = pd.concat(rr).rename(columns={"route_short_name": "route", "trip_headsign": "direction"})
        rt["direction"] = "towards " + rt["direction"]
        rt[["median_runtime_min", "p90_runtime_min"]] = rt[["median_runtime_min", "p90_runtime_min"]].round(1)
        rt.to_csv(os.path.join(out, "trip_runtimes.csv"), index=False)
        files += ["departures_by_hour.csv", "buses_in_service_5min.csv", "trip_runtimes.csv"]
    if routes.stated_headway_min.notna().any():
        sb = stated_by_hour(routes)
        sb.to_csv(os.path.join(out, "stated_service_by_hour.csv"), index=False)
        files.append("stated_service_by_hour.csv")

    systems.to_csv(os.path.join(out, "networks.csv"), index=False)
    catch.to_csv(os.path.join(out, "catchment.csv"), index=False)
    sharing.to_csv(os.path.join(out, "stop_sharing.csv"), index=False)
    fares.drop(columns="city").to_csv(os.path.join(out, "fares_in_feed.csv"), index=False)
    files += ["networks.csv", "catchment.csv", "stop_sharing.csv", "fares_in_feed.csv"]
    if len(excluded):
        excluded.drop(columns=["city", "route_id"]).to_csv(os.path.join(out, "excluded_routes.csv"), index=False)
        files.append("excluded_routes.csv")

    fi = feed["feed_info"].iloc[0]
    tt = t[t.weekday]
    added = {}
    if len(t):
        added = {
            "weekday_trips_both_directions": int(t.weekday.sum()),
            "saturday_trips_both_directions": int(t.saturday.sum()),
            "sunday_trips_both_directions": int(t.sunday.sum()),
            "weekday_first_departure": hhmm(tt.start_min.min()),
            "weekday_last_departure": hhmm(tt.start_min.max()),
            "peak_buses_in_service_weekday": int(profile.weekday_buses.max()),
            "peak_in_service_time": profile.loc[profile.weekday_buses.idxmax(), "time"],
            "share_of_stop_times_marked_timepoint": round(float(tt.timed_share.mean()), 2),
        }
    summary = {
        "pack": pack["slug"], "network_name": pack["network"],
        "source": {"publisher": "PakBus (https://pakbus.app/data)", "feed_id": "mdb-3638",
                   "download_url": sources.loc["pakbus_gtfs", "url"],
                   "downloaded_on": sources.loc["pakbus_gtfs", "downloaded_on"],
                   "sha256": sources.loc["pakbus_gtfs", "sha256"],
                   "feed_calendar_from": str(fi.feed_start_date), "feed_calendar_to": str(fi.feed_end_date),
                   "licence": sources.loc["pakbus_gtfs", "licence"],
                   "population": "Kontur Population: Pakistan, release 2026-12-01, CC BY 4.0",
                   "boundaries": "Kontur Boundaries / OpenStreetMap, ODbL 1.0"},
        "web_page": f"https://datawithowais.github.io/pakistan-transit-open-data/{pack['page']}",
        "code": "https://github.com/datawithowais/transit-city-datasets",
        "study_numbers": {k: (v.item() if hasattr(v, "item") else v) for k, v in city_sum.items()},
        "added_in_this_pack": added,
        "files": files,
    }
    write_json(os.path.join(out, "summary.json"), summary)
    overview(out, pack, routes, t, profile)
    print(pack["slug"], "ok", files, flush=True)
    return summary


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=INK, labelsize=9)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
    ax.set_axisbelow(True)


def overview(out, pack, routes, t, profile):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    if profile is not None:
        x = range(len(profile))
        for k, c in DAY_COLOURS.items():
            ax.plot(x, profile[f"{k}_buses"], color=c, linewidth=1.8, label=k.capitalize(),
                    linestyle="--" if k == "sunday" else "-")
        ticks = list(range(0, len(profile), 36))
        ax.set_xticks(ticks)
        ax.set_xticklabels([profile["time"].iloc[i] for i in ticks])
        ax.set_ylabel("Buses in service", color=INK)
        ax.set_title("Buses running at each moment (routes with a timetable)", loc="left", fontsize=11, color=INK)
        ax.legend(frameon=False, fontsize=9)
    else:
        r = routes.sort_values("stated_first")
        for i, (_, row) in enumerate(r.iterrows()):
            a = to_min(pd.Series([row.stated_first + ":00"]))[0] / 60
            b = to_min(pd.Series([row.stated_last + ":00"]))[0] / 60
            ax.plot([a, b], [i, i], color="#1f5f8b", linewidth=6, solid_capstyle="butt")
        ax.set_yticks(range(len(r)))
        ax.set_yticklabels(r.route_short_name)
        ax.set_xlim(5, 23)
        ax.set_xticks(range(6, 24, 2))
        ax.set_xticklabels([f"{h:02d}:00" for h in range(6, 24, 2)])
        ax.set_title("Stated service hours by route", loc="left", fontsize=11, color=INK)
    _style(ax)
    ax = axes[1]
    r = routes.sort_values("length_km")
    ax.barh(r.route_short_name.astype(str), r.length_km, color="#5b6b7b")
    ax.set_xlabel("Route length, km (feed shape or straight line between stops)", color=INK)
    ax.set_title("Route length", loc="left", fontsize=11, color=INK)
    ax.tick_params(axis="y", labelsize=8 if len(r) > 14 else 9)
    _style(ax)
    ax.grid(axis="y", visible=False)
    fig.suptitle(f"{pack['network']}: routes and scheduled service in the PakBus GTFS feed",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.text(0.01, 0.005, "Source: PakBus GTFS (mdb-3638), non-commercial use. Analysis: Muhammad Owais.",
             fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(os.path.join(out, f"{pack['slug']}-overview.png"), dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    want = set(sys.argv[1:])
    feed = read_feed()
    for p in PAK_PACKS:
        if not want or p["slug"] in want:
            build(p, feed)
