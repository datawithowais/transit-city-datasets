"""The eleven city packs: names, sources and licence notes. Edit here, not in the build scripts."""
import json
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE_URL = "https://github.com/datawithowais/transit-city-datasets"
AUTHOR = "Muhammad Owais, transportation data scientist"

# kaggle_title: at most 50 characters; the Kaggle dataset slug is the title lowercased with spaces as hyphens.
ATLAS_PACKS = [
    {"slug": "paris-metro", "atlas_slug": "paris", "network": "Paris Metro", "city": "Paris",
     "kaggle_title": "Paris Metro GTFS Service Data",
     "notebook_title": "Paris metro in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "ODbL",
     "licence_note": "The feed is published under the Licence Mobilités, a licence based on the Open Database "
                     "License (ODbL) with share-alike terms. Derived data such as these tables should be shared "
                     "under the same terms with attribution to Île-de-France Mobilités. On Kaggle choose ODbL "
                     "(or Other, pointing to the Licence Mobilités).",
     "licence_url": "https://wiki.lafabriquedesmobilites.fr/wiki/Licence_Mobilit%C3%A9s",
     "stations": True, "stations_note": ""},
    {"slug": "new-york-subway", "atlas_slug": "new-york", "network": "New York City Subway", "city": "New York",
     "kaggle_title": "New York Subway GTFS Service Data",
     "notebook_title": "New York subway in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "Other",
     "licence_note": "The Mobility Database catalogue states no licence for this feed. The MTA publishes its "
                     "GTFS data for public use under its own data feed terms. Station names and coordinates "
                     "here are derived from MTA GTFS; check the publisher's terms before reuse. On Kaggle choose "
                     "Other and link the MTA terms.",
     "licence_url": "https://new.mta.info/developers",
     "stations": True,
     "stations_note": "Derived from Metropolitan Transportation Authority (MTA) GTFS; check publisher terms."},
    {"slug": "tokyo-toei-subway", "atlas_slug": "tokyo-toei", "network": "Toei Subway", "city": "Tokyo",
     "kaggle_title": "Tokyo Toei Subway GTFS Service Data",
     "notebook_title": "Tokyo Toei subway in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "CC BY 4.0",
     "licence_note": "The feed is published under CC BY 4.0 by the Tokyo Metropolitan Bureau of Transportation. "
                     "Credit the Bureau when reusing these tables. On Kaggle choose CC BY 4.0.",
     "licence_url": "https://creativecommons.org/licenses/by/4.0/",
     "stations": True, "stations_note": ""},
    {"slug": "madrid-metro", "atlas_slug": "madrid", "network": "Metro de Madrid", "city": "Madrid",
     "kaggle_title": "Madrid Metro GTFS Service Data",
     "notebook_title": "Madrid metro in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "Other",
     "licence_note": "The feed is published by the Consorcio Regional de Transportes de Madrid (CRTM) under its "
                     "open data licence of use, which allows reuse with attribution. On Kaggle choose Other and "
                     "link the CRTM licence; if the CRTM page names CC BY 4.0, choose that instead.",
     "licence_url": "http://www.crtm.es/licencia-de-uso",
     "stations": True,
     "stations_note": "Derived from CRTM / Metro de Madrid GTFS; check publisher terms."},
    {"slug": "berlin-ubahn", "atlas_slug": "berlin", "network": "Berlin U-Bahn", "city": "Berlin",
     "kaggle_title": "Berlin U-Bahn GTFS Service Data",
     "notebook_title": "Berlin U-Bahn in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "CC BY 4.0",
     "licence_note": "The VBB feed is published under CC BY 4.0. Credit Verkehrsverbund Berlin-Brandenburg (VBB) "
                     "when reusing these tables. On Kaggle choose CC BY 4.0.",
     "licence_url": "https://creativecommons.org/licenses/by/4.0/deed.en",
     "stations": True, "stations_note": ""},
    {"slug": "santiago-metro", "atlas_slug": "santiago", "network": "Metro de Santiago", "city": "Santiago",
     "kaggle_title": "Santiago Metro GTFS Service Data",
     "notebook_title": "Santiago metro in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "Other",
     "licence_note": "The feed is published by the Directorio de Transporte Público Metropolitano (DTPM) on its "
                     "GTFS page, which does not name a standard open licence. On Kaggle choose Other and link "
                     "the DTPM page.",
     "licence_url": "https://www.dtpm.cl/index.php/gtfs-vigente",
     "stations": True,
     "stations_note": "Derived from DTPM (Red Metropolitana de Movilidad) GTFS; check publisher terms."},
    {"slug": "bangkok-rail-transit", "atlas_slug": "bangkok", "network": "Bangkok rail transit", "city": "Bangkok",
     "kaggle_title": "Bangkok Rail Transit GTFS Service Data",
     "notebook_title": "Bangkok rail transit in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "CC BY 4.0",
     "licence_note": "The feed is published under CC BY 4.0 by the Office of Transport and Traffic Policy and "
                     "Planning (OTP). Credit OTP when reusing these tables. On Kaggle choose CC BY 4.0.",
     "licence_url": "https://creativecommons.org/licenses/by/4.0/",
     "stations": True, "stations_note": ""},
    {"slug": "kuala-lumpur-rail-transit", "atlas_slug": "kuala-lumpur", "network": "Rapid KL rail",
     "city": "Kuala Lumpur",
     "kaggle_title": "Kuala Lumpur Rail Transit GTFS Service Data",
     "notebook_title": "Kuala Lumpur rail transit in 10 charts: frequency, service hours and busiest stations",
     "kaggle_licence": "Other",
     "licence_note": "The Mobility Database catalogue states no licence for this feed (Prasarana Malaysia). "
                     "On Kaggle choose Other and state that the data are derived from the Prasarana GTFS feed; "
                     "check the publisher's terms before commercial reuse.",
     "licence_url": "https://mobilitydatabase.org/feeds/gtfs/tld-6771",
     "stations": True,
     "stations_note": "Derived from Prasarana Malaysia GTFS; check publisher terms."},
]

PAK_PACKS = [
    {"slug": "karachi-bus-network", "key": "karachi", "network": "Karachi bus network", "city": "Karachi",
     "page": "karachi.html",
     "kaggle_title": "Karachi Bus Network GTFS Service Data",
     "notebook_title": "Karachi bus network in 8 charts: routes, stops and timetable coverage"},
    {"slug": "islamabad-cda-metro", "key": "islamabad", "network": "Islamabad CDA Metro", "city": "Islamabad",
     "page": "islamabad.html",
     "kaggle_title": "Islamabad CDA Metro GTFS Service Data",
     "notebook_title": "Islamabad CDA Metro in 9 charts: frequency, service hours and coverage"},
    {"slug": "peshawar-brt", "key": "peshawar", "network": "Peshawar BRT", "city": "Peshawar",
     "page": "peshawar.html",
     "kaggle_title": "Peshawar BRT GTFS Service Data",
     "notebook_title": "Peshawar BRT in 8 charts: routes, stated frequency and coverage"},
]

for _p in ATLAS_PACKS + PAK_PACKS:
    assert len(_p["kaggle_title"]) <= 50, _p["kaggle_title"]


def kaggle_slug(title):
    return title.lower().replace(" ", "-")


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
