# Khidki
**The window seat to every train in India.** Pick a train on the map, board it, and look out of the window of a realistic 3D coach that follows the real route, sun, moon and timetable. First fully detailed run: **22102 Madurai to Mumbai LTT**.

Every position is an **estimate from a timetable** unless the badge in the app says GPS, Set by you or Reported. Stations, coaches, land and buildings are original models inspired by the real places: close, not exact.

**Open it:** https://shrikantvj.github.io/Train/

Coverage: 5,193 trains from the open timetable can be boarded. 31 have hand-made route data from sources; every other route's scenery and stations are generated and the app says so. See `docs/COVERAGE.md` and `CHANGELOG.md`.

## Run it
```bash
npm install
npm run dev          # http://127.0.0.1:5173
npm run build        # static site in dist/
node tools/pack.mjs  # one self-contained HTML file in dist-single/
npm test             # position, data and planting tests
```
Deep links: `?train=22102&cam=seat&t=2026-12-26T07:30&q=low|medium|high|ultra`.

## How it is made
- `src/` TypeScript and three.js: `core` contracts, `sim` positions, `data` timetable and routes, `world/*` one system per folder, `render` image pipeline, `ui`.
- `blender/` scripts that build every model with Blender's Python module (`pip install bpy`), with baked light in vertex colours. `node tools/asset.mjs <id>` turns a model into streamed detail levels.
- `docs/PLAN.md` game plan, requirements, diagrams. `docs/DATA.md` data. `CREDITS.md` sources and licences.

No software licence has been chosen for the code yet, so default copyright applies.
