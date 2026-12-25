# Khidki: studio plan

**One line.** Khidki ("window seat") lets you pick any train in India, see where it is, and sit inside it, in a realistic 3D world that follows the real route, sun, moon and timetable.

## 1. Game design
The feeling: forehead against the window bars, warm lamp behind you, a full moon over paddy fields, chai coming down the aisle. Calm, tactile, true to place. Not a driving simulator.

Core loop: **Map → pick a train → "Board" → window seat → look, touch, change view → next station arrives → step onto the platform view → keep riding.**

Pillars
1. **It is really there.** Real route, order of stations, coach order, sun and moon position, station boards in the local script. Anything estimated says so.
2. **Close-up beauty.** Dense models, bevels, wear, baked light. Never a flat box near the camera.
3. **Small touches.** Fan, lamp, shutter, berth, socket, water bottle, tea, passing train, horn on a curve, station chime.
4. **Smooth everywhere.** Light is baked, detail streams in by distance, quality adapts to the phone.

Signature ideas
- **"I'm on this train".** Phone GPS, or one tap on "just passed Ariyalur", locks the world to the actual train with no paid feed.
- **Real moon.** moon phase, height and direction are computed for the place and minute you are riding.
- **Journey ribbon.** Scrub the whole 1,700 km as one strip of terrain, light and landmarks.
- **Photo mode** and **chai break**: the vendor passes about every 12 minutes, tap to take a cup that steams on your table.
- **Station drop-in**: jump to any of the 26 stops and watch the train arrive.

## 2. Product requirements (MVP)
| # | Requirement | Done when |
|---|---|---|
| R1 | India map with every train in the open timetable, moving | tap or search finds 22102 in 2 actions |
| R2 | Train sheet: stops, times, status, source of the position | the word "Estimated" shows unless GPS, the user or a reported fix is in use |
| R3 | Ride 22102 end to end | any chainage 0 to 1,700 km loads with right biome, stations and features |
| R4 | Eight cameras: seat, door, cab, chase, drone, trackside, platform, orbit | smooth blends, touch look, pinch zoom |
| R5 | LHB sleeper interior with interactions | at least 8 things respond to touch |
| R6 | Stations with real names in 2 or 3 scripts | boards correct for all 26 stops |
| R7 | Day, dusk, night from real sun and moon | matches almanac to 1 degree |
| R8 | Runs on low to high phones | tiers from 250k to 2.5M triangles, governor holds frame time |
| R9 | Any other train can be boarded | generic route builder works for sampled trains |

Not in MVP: ticketing, accounts, exact interlocking or signal aspects, photo-exact station copies.

## 3. Art direction
Look: natural light photography, 35 mm lens, AgX tone curve, restrained saturation. Haze is the depth cue; India in December is dry gold, dusty green, red and black soil. Night is deep blue with pools of warm sodium and cool white LED. Every surface has dust below knee height. Nothing is pure white or pure black. UI is quiet, dark glass, one accent (signal amber #FFB23E), type is set once and small. Motion eases, never bounces.

High-poly budget near the camera (LOD0): loco 180k, coach shell 70k, bogie 60k, full sleeper interior 300k, station kit pieces 2k to 40k, palms 15k to 30k. LOD1 about 35%, LOD2 about 8%.
Light is baked per vertex (`COLOR_0`: lamp light + sky visibility). Tiling PBR sets by material name `T_<set>__use`, UVs in metres.

## 4. Architecture
```mermaid
flowchart LR
  subgraph Offline
    OD[Open timetable CC0] --> DP[tools/data] --> DB[(public/data)]
    BL[Blender scripts] --> GLB[blender/out] --> LOD[tools/asset.mjs] --> AS[(public/assets)]
    BL --> TX[(public/textures)]
  end
  subgraph Browser
    UI[ui + map] <--> BUS((bus))
    DB --> DS[data store] --> SIM[sim: position, live providers] --> ENG[engine]
    AS --> LIB[asset library] --> ENG
    ENG --> SKY[sky] --> TER[terrain] --> TRK[track] --> STN[station] --> SCT[scatter] --> TRN[train] --> INT[interior] --> CAM[cameras] --> POST[render]
    BUS <--> ENG
  end
```
```mermaid
sequenceDiagram
  participant U as You
  participant M as Map
  participant S as Sim
  participant W as World
  U->>M: search 22102
  M->>S: position now
  S-->>M: chainage, speed, source (GPS, you, reported, timetable)
  U->>W: Board
  W->>W: stream sky, land, train, coach
  U->>S: "I'm on this train" (GPS or tap a station)
  S-->>W: correction, eased over seconds
```
Rules: systems read `ctx` and never call each other; talk through the bus. World positions are doubles, scene is re-based every 1.5 km. Shared types live in `src/core/contracts.ts`, vehicle sizes in `blender/lib/specs.py`, land description in `src/world/biomes.ts`.

## 5. Folders and owners (one owner each, no overlaps)
| Path | Owner |
|---|---|
| src/core, src/app/{main,engine,systems}.ts, src/assets, dev/harness.ts, dev/viewer.*, tools/{asset,shot,slot}* , blender/lib | Lead |
| blender/assets/<name>.py + blender/out/<name>.glb + public/assets/<name>.* | the asset's agent |
| public/textures, blender/materials | Materials |
| tools/data, src/data, data/build, public/data | Data |
| data/source/route22102/{geography,biomes}.json | Geography |
| data/source/route22102/{stations,consist,timetable}.json, docs/research/live-sources.md | Stations |
| src/sim, tests/sim | Sim |
| src/world/<system>, dev/<system>.* | that system's agent |
| src/render, src/ui, src/ui/map, src/audio, src/app/cameras | one agent each |

Asset ids: `wap7`, `bogie_fiat`, `bogie_wap7`, `lhb_sleeper`, `lhb_general`, `lhb_ac3`, `lhb_ac2`, `lhb_eog`, `int_sleeper`, `int_ac3`, `track_kit`, `ohe_kit`, `signal_kit`, `stn_kit`, `stn_stalls`, `lm_bridges`, `lm_tunnels`, `lm_tamil`, `lm_deccan`, `bld_stations`, `veg_palms`, `veg_trees`, `veg_ground`, `props_rural`, `props_urban`, `props_life`.

## 6. Schedule
Wave 1 build everything in parallel → lead integrates → Wave 2 fixes and new content from screenshots → Wave 3 fresh-eyes review, performance, phones → delivery.
