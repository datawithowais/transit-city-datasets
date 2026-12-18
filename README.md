# Transit city datasets

Ready-to-use tables of scheduled public transport service for eleven cities, one folder per city, each with a Kaggle-style description and a notebook that charts it. Every number comes from an open GTFS timetable and matches the web page it was first published on.

By Muhammad Owais, transportation data scientist.

| Folder | Network | Kaggle dataset title | Size | Suggested Kaggle licence | Web page | Notebook |
|---|---|---|---|---|---|---|
| [paris-metro](paris-metro/README.md) | Paris Metro | Paris Metro GTFS Service Data | 567 KB | ODbL | [page](https://datawithowais.github.io/world-metro-atlas/cities/paris.html) | [notebook](notebooks/paris-metro.ipynb) |
| [new-york-subway](new-york-subway/README.md) | New York City Subway | New York Subway GTFS Service Data | 721 KB | Other | [page](https://datawithowais.github.io/world-metro-atlas/cities/new-york.html) | [notebook](notebooks/new-york-subway.ipynb) |
| [tokyo-toei-subway](tokyo-toei-subway/README.md) | Toei Subway | Tokyo Toei Subway GTFS Service Data | 224 KB | CC BY 4.0 | [page](https://datawithowais.github.io/world-metro-atlas/cities/tokyo-toei.html) | [notebook](notebooks/tokyo-toei-subway.ipynb) |
| [madrid-metro](madrid-metro/README.md) | Metro de Madrid | Madrid Metro GTFS Service Data | 446 KB | Other | [page](https://datawithowais.github.io/world-metro-atlas/cities/madrid.html) | [notebook](notebooks/madrid-metro.ipynb) |
| [berlin-ubahn](berlin-ubahn/README.md) | Berlin U-Bahn | Berlin U-Bahn GTFS Service Data | 474 KB | CC BY 4.0 | [page](https://datawithowais.github.io/world-metro-atlas/cities/berlin.html) | [notebook](notebooks/berlin-ubahn.ipynb) |
| [santiago-metro](santiago-metro/README.md) | Metro de Santiago | Santiago Metro GTFS Service Data | 236 KB | Other | [page](https://datawithowais.github.io/world-metro-atlas/cities/santiago.html) | [notebook](notebooks/santiago-metro.ipynb) |
| [bangkok-rail-transit](bangkok-rail-transit/README.md) | Bangkok rail transit | Bangkok Rail Transit GTFS Service Data | 407 KB | CC BY 4.0 | [page](https://datawithowais.github.io/world-metro-atlas/cities/bangkok.html) | [notebook](notebooks/bangkok-rail-transit.ipynb) |
| [kuala-lumpur-rail-transit](kuala-lumpur-rail-transit/README.md) | Rapid KL rail | Kuala Lumpur Rail Transit GTFS Service Data | 290 KB | Other | [page](https://datawithowais.github.io/world-metro-atlas/cities/kuala-lumpur.html) | [notebook](notebooks/kuala-lumpur-rail-transit.ipynb) |
| [karachi-bus-network](karachi-bus-network/README.md) | Karachi bus network | Karachi Bus Network GTFS Service Data | 107 KB | Other (non-commercial) | [page](https://datawithowais.github.io/pakistan-transit-open-data/karachi.html) | [notebook](notebooks/karachi-bus-network.ipynb) |
| [islamabad-cda-metro](islamabad-cda-metro/README.md) | Islamabad CDA Metro | Islamabad CDA Metro GTFS Service Data | 207 KB | Other (non-commercial) | [page](https://datawithowais.github.io/pakistan-transit-open-data/islamabad.html) | [notebook](notebooks/islamabad-cda-metro.ipynb) |
| [peshawar-brt](peshawar-brt/README.md) | Peshawar BRT | Peshawar BRT GTFS Service Data | 68 KB | Other (non-commercial) | [page](https://datawithowais.github.io/pakistan-transit-open-data/peshawar.html) | [notebook](notebooks/peshawar-brt.ipynb) |

## Two families of packs

- **World Metro Atlas cities** (Paris, New York, Tokyo Toei, Madrid, Berlin, Santiago, Bangkok, Kuala Lumpur): lines, stations with coordinates, departures by hour, trains in service every 5 minutes and trip running times. Built with the atlas method (`src/atlas_method`, copied from the World Metro Atlas repository) on the same feed files and sample days, and checked against the published atlas outputs.
- **Pakistan cities** (Karachi bus network, Islamabad CDA Metro, Peshawar BRT): routes, stop spacing, walking catchment and, where the feed has trips, departures by hour, buses in service and running times. The route selection is read from the published study outputs, so it is exactly the study's selection. The source feed's terms allow non-commercial use, so these packs hold aggregates only: no stop coordinates and no stop-level tables.

## Rebuild

```
pip install -r requirements.txt
py -3 src/build_atlas_packs.py        # needs the raw atlas feeds (WMA_DATA)
py -3 src/build_pakistan_packs.py     # needs the PakBus feed (PTOD_RAW) and the study outputs (PTOD_REPO)
py -3 src/write_readmes.py
py -3 src/make_notebooks.py
py -3 src/run_notebooks.py           # executes the notebooks in place
```

Raw feeds are not included in this repository. Download them from the Mobility Database with the feed ids given in each pack's README.

## Kaggle

Published on Kaggle (each notebook runs on its dataset):

| Network | Dataset | Notebook |
|---|---|---|
| Paris Metro | [dataset](https://www.kaggle.com/datasets/awaisakhan/paris-metro-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/paris-metro-in-10-charts-gtfs-service-analysis) |
| New York Subway | [dataset](https://www.kaggle.com/datasets/awaisakhan/new-york-subway-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/new-york-subway-in-10-charts-gtfs-analysis) |
| Tokyo Toei Subway | [dataset](https://www.kaggle.com/datasets/awaisakhan/tokyo-toei-subway-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/tokyo-toei-subway-in-10-charts-gtfs-analysis) |
| Madrid Metro | [dataset](https://www.kaggle.com/datasets/awaisakhan/madrid-metro-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/madrid-metro-in-10-charts-gtfs-analysis) |
| Berlin U-Bahn | [dataset](https://www.kaggle.com/datasets/awaisakhan/berlin-u-bahn-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/berlin-u-bahn-in-10-charts-gtfs-analysis) |
| Santiago Metro | [dataset](https://www.kaggle.com/datasets/awaisakhan/santiago-metro-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/santiago-metro-in-10-charts-gtfs-analysis) |
| Bangkok rail transit | [dataset](https://www.kaggle.com/datasets/awaisakhan/bangkok-rail-transit-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/bangkok-rail-transit-in-10-charts-gtfs-analysis) |
| Kuala Lumpur rail transit | [dataset](https://www.kaggle.com/datasets/awaisakhan/kuala-lumpur-rail-transit-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/kuala-lumpur-rail-in-10-charts-gtfs-analysis) |
| Karachi bus network | [dataset](https://www.kaggle.com/datasets/awaisakhan/karachi-bus-network-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/karachi-bus-network-in-8-charts-gtfs-analysis) |
| Islamabad CDA Metro | [dataset](https://www.kaggle.com/datasets/awaisakhan/islamabad-cda-metro-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/islamabad-cda-metro-in-9-charts-gtfs-analysis) |
| Peshawar BRT | [dataset](https://www.kaggle.com/datasets/awaisakhan/peshawar-brt-gtfs-service-data) | [notebook](https://www.kaggle.com/code/awaisakhan/peshawar-brt-in-8-charts-gtfs-analysis) |

`notebooks/TITLES.csv` lists, for each pack, the Kaggle dataset title (at most 50 characters), the notebook title and the input path Kaggle will create from the title. The notebooks find their data under `/kaggle/input` automatically and fall back to the local pack folder.

## Licence

Code: MIT (see `LICENSE`). Data: each folder keeps the licence of its source feed, stated in its README. The Pakistan packs are for non-commercial use only.
