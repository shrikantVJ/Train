# Data: what is real, where it came from, how it is packed

Rebuild (raw downloads in `$KHIDKI_DL`, default `/tmp/dl`):
`python3 tools/data/build.py && python3 tools/data/build_map.py && python3 tools/data/build_route.py`
Run only `build_route.py` after editing anything in `data/source/route22102/`.

## Sources and licences
| What | Source | Licence | Note |
|---|---|---|---|
| Trains, stop times, stations | github.com/datameet/railways (`stations.json`, `trains.json`, `schedules.json`) | CC0 | Community snapshot from about 2016. Numbers, times and stops may have changed. No Vande Bharat trains. It has no running days. |
| 22102 times, layouts, consist, features | `data/source/route22102/*.json` | cited per item | Overrides the snapshot, which does not contain 22102 |
| Rail alignment, 86,600 km | github.com/datta07/INDIAN-SHAPEFILES `INDIA/INDIAN_RAILWAYS.geojson` | MIT (repository licence) | The repository does not name its upstream survey. Check before a commercial release. |
| Ground height, 1/12 degree (about 9 km) | ITU-R P.1511-2 topography as shipped in the PyPI package `itur` 0.5.0 | package is MIT; the grid is an ITU digital product, check ITU terms before a commercial release | Coarse. Hills between stations are estimates. |
| Border, states, rivers, lakes, cities | Natural Earth 10m, India point of view (`ne_10m_admin_0_countries_ind`) | public domain | |

## Files in public/data
- `india.bin.gz`: all trains, stations, rail geometry per hop. Layout in `tools/data/build.py` (section "pack"), reader in `src/data/pack.ts` and `network.ts`.
- `dem.bin.gz`: height grid. `rivers.json.gz`: `[name, rank, lat, lon]` where a named river meets a railway.
- `india_map.json.gz`: vector layers for the map. Schema at the top of `tools/data/build_map.py`. Its `rails` are the same curves that `positions()` moves trains along.
- `route_22102.json.gz`: `RouteData` for 22102.
- `detailed.json`: `{"routes": [...]}`, the trains that have a `route_<no>.json.gz`. Add a number once its file is in place. `routeQuality(no)` and `routeQualityCounts()` in `src/data` read it.
- `cities.json`: `[name, lat, lon, people]`, 213 Indian cities from Natural Earth (`tools/data/build_cities.py`; needed after a clean rebuild).

## Cleaning (counts in data/build/clean_report.json)
22 trains without usable times dropped, 5,184 remain with 22102. 5 stations with impossible coordinates and 258 others without any are placed by time along the rails between their neighbours (`approx`). 26 could not be placed. 99 stations that sat on a yard or branch track beside the line their trains use were moved to it. Small backward steps in time are clamped. Every pair of consecutive stops is routed over the real rail network; 34 of 10,088 pairs found no path and are straight lines.

## Conventions
- `TrainSummary.days` = 0 means running days are unknown. `positions()` then treats the train as daily, so a train longer than 24 h shows once per run. All of this is a timetable estimate, never live.
- A stop is a halt when arrival and departure differ. Rows with equal times are stations passed. Local trains that never differ are taken to halt everywhere.
- `Stop.km` is the timetable distance; `s` is measured on our curve. 22102: 1,689 km of curve against 1,709 km official, 1.2% short.
- Routes start 1,500 m before the first station (so the whole train has track under it) and run 350 m (22102) or 700 m past the last. Take a station's `s` from `passing`, or `track.nearest`; never assume the first stop is s = 0.
- 22102 curves: at least about 230 m radius in the Bhor Ghat, 380 m elsewhere. Height is fitted exactly to the stations' published heights.
- Any other train: `src/data/route.ts` builds it in about 10 to 100 ms, `approxGeometry: true`. Station layouts, river widths, small streams, level crossings, town extents, biomes and coach order are estimates by rule. 33 pairs of stops (`src/data/gaps.ts`) have no rail data and are drawn straight; a route that uses one says so in `sources`. Check every train with `node tools/data/coverage.mjs` (see COVERAGE.md). Where a train changes direction at a station, the line doubles back; we draw a balloon loop there (artistic).
