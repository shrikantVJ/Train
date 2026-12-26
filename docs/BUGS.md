# Bugs found by riding

Night of 25 to 26 December 2026. Phone size, medium unless noted. Severity: A breaks a view, B looks wrong at a glance, C small.
Pictures are in `shots/fe/`, made with `node tools/ride.mjs` (see the top of that file).

| # | Train, place, view | Fault | Sev | State |
|---|---|---|---|---|
| 1 | All trains, `src/app/budget.ts` line 19 | The two statements `this.wait -= dt; if (this.wait > 0) return false;` stand behind a `//` on the same line, so they never run. The triangle budget cuts detail on every frame without waiting for the last cut to show, and overshoots to its floor. Put them on a line of their own. | A | open, engine owner |
| 2 | 22102 and 22101, whole route, notes | Notes along the line showed up to 14 km from the place they speak of (published km against our shorter line) | B | fixed, `src/ui/scale.ts` |
| 3 | 10103, 22119, 16345, journey ribbon | Station dots, "near" names and km from the start were up to 100 km off, because published km on the Konkan line are inflated | B | fixed, same file |
| 4 | Any researched train, after a time jump | The note stayed up although the place was gone; and it covered the window for 2 minutes | B | fixed: cleared on a jump, closes by itself after about 15 s |
| 5 | Any, opposite track | No sleepers when the camera stands more than 9 m to the left of our line (alongside, trackside) or slides sideways only | B | fixed |
| 6 | 12002, 12301 and others with WAP-5, cab | Eye 1.2 m too far forward, in front of the windscreen | A | fixed |
| 7 | Vande Bharat and local trains, coach list | First car called "Locomotive" and "Eng" | C | fixed |
| 8 | Trains with ICF or suburban coaches | Halts, crossings and GPS used 24 m a coach, so the rake stood up to 25 m off the platform centre | C | fixed |
| 9 | All tunnels | One stone in five of the lining was black, like missing blocks: the baked light has none there | B | fixed in `structures.ts`; the bake in `lm_tunnels.py` should be repaired |
| 10 | Any train in a tunnel, open door | Our own coach was pitch black beside a well-lit wall | B | fixed: wall lamps light the train (`pool.ts`) |
| 11 | Researched trains with a note on screen | When the controls fade the note hung in the middle of the picture | B | fixed: it slides down into their place |
| 12 | 12951, Surat platform | `computeBoundingSphere NaN`: station `InstSet` meshes (attributes position, normal, color, uv, aTint, aSurf) with 60 and 515 vertices have NaN in `position`. Every other mesh is fine, so look at `flatLod`, `decimate` and `wholeFlat` in `src/world/station/pool.ts` | C | open, station owner |
| 13 | 12951, Surat platform, medium | 784k triangles with detail at 0.27; the limit is 600k | B | open, station owner |
| 14 | Any, first load | Console: `glGenerateMipmap: Texture format does not support mipmap generation` | C | open, asset owner |
| 15 | 12123, 22102, hills seen from the line on the ghat | Far hills are sharp pyramids at dusk | C | open, terrain owner |
| 16 | 26401, 22436, 12002 and all chair car trains, first look from the seat | The ride opened in seat 39, on the aisle, so wall filled half the picture | A | fixed: it opens in window seat 20 |
| 17 | 12002, 22436, 47215, first look from the seat | The eye stood a hand from the glass and looked straight out: no window frame, no coach, as if floating | A | fixed: looks forward past the frame and the seat ahead |
| 18 | Every train at every halt | The train stood up to 250 m past the platform end, because platforms were laid out from the station's middle and the train from its nose | A | fixed in `src/world/track/layout.ts`; both now share the middle |
| 19 | 26401 at Sangaldan, alongside | A train on the other line filled the picture | B | fixed: the camera rises and looks over it |
| 20 | 26401, orbit and others | Chair car curtain at the lowest level is torn into flat strips | C | open, interior owner |
| 21 | All electric engines, cab | The driver's display always read 109 km/h, and the needles never moved | B | fixed: gauges are drawn live (`src/world/train/dash.ts`) |
| 22 | All electric engines, cab | The sun visor was a solid black slab over a third of the windscreen | B | fixed: smoked glass |
| 23 | Any, outside views, track beyond 30 m | Sleepers broke into dark flickering patches with a hard end | B | fixed: the painted far sleepers take over earlier when the camera is low |
| 24 | 47215 Lingampalli platform, medium | 888k triangles, over the limit | B | open, station owner (see 13) |
| 25 | Any train by night, alongside and platform | Windows of the nearer simple coaches were flat pale panes with torn dark edges | B | fixed: a compartment with berths and lamps is worked out behind each pane; most splinters gone |
| 26 | 12301 and others, cab | The windscreen lay like milk over the view | B | fixed |
| 27 | 47215 cab | Half the picture was black cab lining; no instruments in this cab | C | eye moved closer; instruments still missing |
| 28 | 22102, phones | Coaches of types AC 3, AC 2, general and power car have no level 1 file in `tools/pack.json`, so one standing next to the camera looks crude. Adding level 1 for `lhb_ac3` and `lhb_general` costs 1.2 MB | C | open, asset owner |
| 29 | 22102 at 10:40, alongside | Track and no train: after a jump of 60 m or more the train was culled against the old camera place. Seen at 1 to 2 frames a second and for one frame after every scrub | A | fixed: the whole train is drawn on such a frame |
| 30 | 26401, middle of the Chenab bridge, 08:36, seat and alongside | The valley under the deck is a blank white sheet. Ground mist is laid at rail level and thickens by e to the 0.14 per metre below it, so 300 m down it is solid. Clamp the height in `kLayer` a few metres under the rails, or drop the mist over deep valleys | A | open, sky owner (`kHaze` in `src/world/sky/fog.ts`) |
| 31 | 26401, same place | One near hill is a perfect needle | B | open, terrain owner |
| 32 | 10103 Konkan tunnels, cab, medium | 1.1 million triangles: fifty full lining pieces of 6,500 each | A | fixed: beyond about 50 m a light bore of 500 stands in |
| 33 | Many, alongside, low sun | Half of the engine's side was darker with a hard upright edge (the shadow shape lay on the body) | B | fixed: slimmer shadow shape |
| 34 | 10103, 26401 far hills | Fluted needles and curtains of rock on the skyline | B | open, terrain owner |
| 35 | 10103 south of Karanjadi, alongside | Trees beside the line show as blocks of coloured squares. Detail stood at its floor of 0.25, so far-tree pictures were used 30 m away; this follows from 1 and 32 | B | open until 1 is fixed |
| 36 | All engines and coaches, outside views, all tiers | Panels lit unevenly: half of an engine bright, half dark, blobs of light by doors. Reducing the models had tilted the normals of the flat sides | A | fixed at load in `pool.ts` (`evenSides`) |
| 37 | 52451, 47215 and other diesel and suburban trains, cab | A bare cream wall under the windscreen | B | fixed: a small display on the desk, eye nearer the glass |
| 38 | 22436 at 09:12 in Uttar Pradesh, alongside | A Tamil gopuram beside the line on the Ganga plain | B | open, settlement owner: `worship()` in `src/world/settlement/plan.ts` falls back to `gopuram_small` everywhere outside Maharashtra. Use `temple_mh` for gangetic, himalaya_foot, thar, malwa, assam and odisha_coast |
| 39 | 22436 Kanpur Central, platform | Red table hills behind the station; the plain there is flat | B | open, terrain owner |
| 40 | 22436 entering Kanpur, orbit | The lens sank into a long slow train on the other line | A | fixed: it stays above as long as that train is beside it |
| 41 | Back to the map and boarding again, three times | About 100 pictures and 300 shapes stayed on the graphics chip after each ride (257, 356, 469 pictures) | A | fixed in `src/app/main.ts`: everything sent to the graphics chip during a ride is listed and given back; on the map 0 pictures, 0 shapes and 0 programs are left (seen over three boardings). Also worth doing: `mats` at the top of `src/world/scatter/models.ts` is a plain Map that keeps every ride's materials in ordinary memory, make it a WeakMap |
| 42 | Any ride, dragging the journey strip | Words in the dock got selected in blue, and the time label lay over the km text | C | fixed |
| 43 | 12301, 55 to 75 km from Kanpur side, seat and chase, medium | 0.93 to 1.18 million triangles even at detail 0.25: `settlement/settlement` draws 433k and `settlement/lm_tamil` 253k at full size, whatever the detail. The Tamil temple is bug 38, so mending that alone saves a fifth | A | open: settlement owner. Cut far buildings by distance and let `detail` lower the count |
| 44 | 16346 Netravati, trackside and platform view, before Madgaon | The photographer stood 5 m past a mast and looked back at it: the mast hid the middle of the picture while the coaches went by | B | fixed: `shortOfMast` in `src/app/cameras/lineside.ts` stands just short of a mast, never past one |
| 45 | 59046 standing at Valsad, Alongside picked from the seat | On the long glide from your own coach to the engine the camera fell 20 m behind its aim, slipped between the lines and stared at a dark coach side 1 m away | A | fixed in `src/app/cameras/follow.ts`: the place along the train is now measured from the coach it looks at |
| 46 | 22102 on the Krishna bridge, low, From above | The river shows large grey patches with hard edges, like a camouflage cloth | C | open: water owner, soften or fade `shine` patches beyond about 300 m |
| 47 | 12779 at the foot of Dudhsagar (km 68.4), seat on the right | A smooth bald brown dome stands behind the pool, with no trees and no rock, between wooded hills | C | open: terrain owner |
| 48 | 22436, Driver, medium | The three screens on the desk show plain bars, not the live numbers the WAP 7 has | C | open: `Panel` in `src/world/train/dash.ts` can draw them once the screens of `vande_dtc` have their own material |
