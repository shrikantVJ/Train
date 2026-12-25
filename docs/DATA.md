# Data: what is real, where it came from, how it is packed

Rebuild (raw downloads in `$KHIDKI_DL`, default `/tmp/dl`):
`python3 tools/data/build.py && python3 tools/data/build_map.py && python3 tools/data/build_route.py`
Run only `build_route.py` after editing anything in `data/source/route22102/`.
The other researched trains: `python3 tools/data/detail.py <no> [...] [--fresh]`, then `python3 tools/data/patch_detailed.py`. See "Researched trains" below.

## Sources and licences
| What | Source | Licence | Note |
|---|---|---|---|
| Trains, stop times, stations | github.com/datameet/railways (`stations.json`, `trains.json`, `schedules.json`) | CC0 | Community snapshot from about 2016. Numbers, times and stops may have changed. It has no running days and no Vande Bharat trains; nine newer trains were added by hand (`patch_detailed.py`). |
| Researched trains: times, coach order, platforms, bridges, tunnels, captions | `data/source/route<no>/*.json` | facts only, page address on each item | Mostly ixigo.com and etrain.info (times, coach order), Wikipedia, structurae.net, PIB, Konkan Railway, Indian Railways heritage list. Read 25 December 2026. |
| 22102 times, layouts, consist, features | `data/source/route22102/*.json` | cited per item | Overrides the snapshot, which does not contain 22102 |
| Rail alignment, 86,600 km | github.com/datta07/INDIAN-SHAPEFILES `INDIA/INDIAN_RAILWAYS.geojson` | MIT (repository licence) | The repository does not name its upstream survey. Check before a commercial release. |
| Ground height, 1/12 degree (about 9 km) | ITU-R P.1511-2 topography as shipped in the PyPI package `itur` 0.5.0 | package is MIT; the grid is an ITU digital product, check ITU terms before a commercial release | Coarse. Hills between stations are estimates. |
| Border, states, rivers, lakes, cities | Natural Earth 10m, India point of view (`ne_10m_admin_0_countries_ind`) | public domain | |

## Files in public/data
- `india.bin.gz`: all trains, stations, rail geometry per hop. Layout in `tools/data/build.py` (section "pack"), reader in `src/data/pack.ts` and `network.ts`.
- `dem.bin.gz`: height grid. `rivers.json.gz`: `[name, rank, lat, lon]` where a named river meets a railway.
- `india_map.json.gz`: vector layers for the map. Schema at the top of `tools/data/build_map.py`. Its `rails` are the same curves that `positions()` moves trains along.
- `route_22102.json.gz`: `RouteData` for 22102.
- `route_<no>.json.gz`, `facts_<no>.json`: one researched train each, same shapes as 22102. In the facts file `km` is a share of the whole curve times the last stop's km, `side` is -1 left, 1 right, 0 across.
- `detailed.json`: `{"routes": [...]}`, the trains that have a `route_<no>.json.gz`. Add a number once its file is in place. `routeQuality(no)` and `routeQualityCounts()` in `src/data` read it.
- `cities.json`: `[name, lat, lon, people]`, 213 Indian cities from Natural Earth (`tools/data/build_cities.py`; needed after a clean rebuild).

## Researched trains
One train is a small file `tools/data/routes/r<no>.py`: timetable, coach order, land types, bends and grades, which earlier trains to borrow from. Everything beside the track lives in the shared gazetteer `tools/data/gaz/<region>.py`, tied to station codes or coordinates, so a place written once shows on every train that passes it. Each region file may hold `ST` (platforms, height, page), `ELEV_EST`, `GUESS`, `RIVERS`, `PLACES`, `TOWNS`, `FACTS`; names of stations are in `gaz/names*.tsv` (English, Hindi, local script).
- To add a train: write `routes/r<no>.py` (copy a short one such as r12002), run `detail.py <no>`, add what it says is missing, run `patch_detailed.py`, `node tools/data/coverage.mjs --only <no>`, put the number in `detailed.json`, run `npx vitest run tests/data`.
- `approx: false` only where the item itself (length, spans, place) has a page. "place estimated" in a source means the size is published and the spot is ours. `typical: 1` marks filler such as village temples and crossings.
- Old station codes from the 2016 table are kept (CSTM, MGS, ALD, JHS, HBJ, GR, UHP, CHKB); today's code is `codeNow` in the source files.
- A train that runs back over a researched route uses `routes/back.py` (22101 from 22102, 12952 from 12951). Captions that speak of left, right or ahead need a second wording in `REVERSED` (gaz/facts.py).
- `BORROW` takes features another train's researchers placed on shared track, `BORROW_FACTS` takes captions by title and turns left and right round when the train runs the other way.
- Hand-drawn pieces of rail, where the survey has a hole: Kanpur Central, Guntakal north, the Daund chord, Jalandhar City, Manmad east curve and Ankai (`LINKS` in detail.py). Trains that change ends (Visakhapatnam, Londa, Pune; `TURN`) run through a loop that does not exist.
- Konkan line: published kilometres are fare distances, about 40% above the rails. Between Bakkal and Banihal (Kashmir) the surveyed line is 14% short, so long tunnels are drawn 14% short; `realLengthM` has the true figure.
- A bridge or tunnel whose spot is estimated is moved off a platform it would cut through (up to 480 m, when there is room).
- `TIGHT` with a fifth item uses a smoother that spreads the turning instead of averaging points, so horseshoe curves keep their radius (58501: largest shift 48 m). Use it for new hill lines.
- Chenab and Anji bridges are drawn as plain spans: no model of the arch or the cable-stayed tower yet.
- The map list and the ride agree: `patch_detailed.py` writes today's times, days and distance of these trains into `india.bin.gz`. It also gives the Udyan Express its new number (16529 to 11301, 16530 to 11302), runs 12002 on to Rani Kamlapati and 12015 on to Daurai, gives 58501 two halts it lacked, puts Kirandul in its right place (it stood 13 km too far north), and adds nine trains missing there: Vande Bharats 22223, 22226, 22227, 22301, 22436, 22439 and 26401 (with the 20 stations and rails from Katra to Srinagar), the Tejas 22119 and 22101, the way back of 22102. The return train 11302 keeps its 2016 times.

## Cleaning (counts in data/build/clean_report.json)
22 trains without usable times dropped, 5,184 remain with 22102 (5,193 with the nine newer trains added since). 5 stations with impossible coordinates and 258 others without any are placed by time along the rails between their neighbours (`approx`). 26 could not be placed. 99 stations that sat on a yard or branch track beside the line their trains use were moved to it. Small backward steps in time are clamped. Every pair of consecutive stops is routed over the real rail network; 34 of 10,088 pairs found no path and are straight lines.

## Conventions
- `TrainSummary.days` = 0 means running days are unknown. `positions()` then treats the train as daily, so a train longer than 24 h shows once per run. All of this is a timetable estimate, never live.
- A stop is a halt when arrival and departure differ. Rows with equal times are stations passed. Local trains that never differ are taken to halt everywhere.
- `Stop.km` is the timetable distance; `s` is measured on our curve. 22102: 1,689 km of curve against 1,709 km official, 1.2% short.
- Routes start 420 m (researched trains other than 22102) or 1,500 m before the first station and run 350 m (22102), 420 m or 700 m past the last. Take a station's `s` from `passing`, or `track.nearest`; never assume the first stop is s = 0.
- 22102 curves: at least about 230 m radius in the Bhor Ghat, 380 m elsewhere. Height is fitted exactly to the stations' published heights.
- Any other train: `src/data/route.ts` builds it in about 10 to 100 ms, `approxGeometry: true`. Station layouts, river widths, small streams, level crossings, town extents, biomes and coach order are estimates by rule. 33 pairs of stops (`src/data/gaps.ts`) have no rail data and are drawn straight; a route that uses one says so in `sources`. Check every train with `node tools/data/coverage.mjs` (see COVERAGE.md). Where a train changes direction at a station, the line doubles back; we draw a balloon loop there (artistic).
