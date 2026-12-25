# 22102 rolling stock and line notes

## The rake (`consist.json`)
Order in the direction of travel, engine first:
`WAP-7, SLR, GN, GN, A1, B7 to B1, S9 to S1, GN, EOG` (22 coaches).

- **Best evidence.** etrain.info and easemytrip.com each list both directions. 22101 runs `engine, power car, GN, S1 to S9, B1 to B7, A1, GN, GN, guard`. 22102 is the reverse. That fits one rake pulled from the other end, with no reversal on the way.
- **Against it.** ixigo and trainman still show S1 first for 22102, with six B coaches. Wikipedia lists 12 sleepers and four AC-3, which looks older. etrain shows one GN next to the engine for 22102 but two on the same end for 22101; easemytrip shows two both ways, so we use two.
- So S coaches are in the **back half** of the train: counting from the engine, S9 is the 12th coach and S1 the 20th of 22. The coach number on the door is the final word: if S1 is near the engine today, reverse coaches A1 to S1.
- **Generic asset use.** The SLR is an LSLRD (guard, luggage, disabled access, 31 to 46 seats). There is no model of its own, so it uses `lhb_general` and may use `lhb_eog`.

## Vehicles
| Item | Figure |
|---|---|
| LHB body length, over couplers | 23.54 m, 24.0 m |
| LHB width, height | 3.24 m, 4.039 m (AC-3: 4.25 m) |
| Bogie centres, floor height | 14.9 m, 1.32 m |
| Seats or berths | sleeper 80, AC-3 72, AC-2 52, general 100 |
| Speed limit by coach | 130 km/h non-AC, 160 km/h AC, so this train is limited to 130 |
| Common LHB livery | red and grey since 2016 (this rake's livery is our assumption) |
| WAP-7 length over buffers, width | 20.562 m, 3.152 m |
| WAP-7 height, pantograph down | 4.255 m |
| WAP-7 weight, power, top speed | 123 t, 6,120 hp continuous, 140 km/h |
| Kalyan shed | 87 WAP-7 (Wikipedia) |

Two figures differ from `blender/lib/specs.py`: floor height there is 1.303 m, and AC-3 coaches use the standard roof height.

## The line
| Section | Notes |
|---|---|
| Villupuram to Tiruchchirappalli (chord) | 110 km/h in April 2025, 130 planned |
| Chengalpattu to Arakkonam | **single line**, 68 km. Doubling approved in May 2026, so no second track in the scene |
| Guntakal to Renigunta | double, 130 km/h |
| Guntakal to Raichur | double, automatic signals throughout since 16 October 2026 |
| Raichur to Wadi | double, 102 km |
| Wadi to Daund | 342 km raised from 110 to 130 km/h (January 2025). LTT to Madurai is named among the trains |
| Khandala to Palasdari (down the Bhor Ghat) | up to 1 in 37. Nearly every train stops briefly at **Monkey Hill** for a brake check. `passing[].technicalHalt` marks it. Goods trains are held to 60 km/h; we found no passenger figure |

Zones: Renigunta to Mantralayam Road moved to the new South Coast Railway (SCoR) on 1 June 2026. Tiruttani and the stations before it are Southern, Wadi onwards is Central.

## Distances
The published 1,709 km is not the track length. Southern Railway's 2025 map gives real distances as far as Renigunta, and another timetable site gives 1,695 km in total. Both are in `timetable.json`: `km` is what timetables print, `kmTrack` is close to the rails. The brief asked about Vriddhachalam to Villupuram (54 km): it is right. The map gives 54.6 km. The slow 71 minutes there are spare time in the timetable.

## Station data: how sure we are
- **Platform counts and heights**: Wikipedia and indiarailinfo, listed per station. Known conflicts are in `notes`.
- **Platform used**: ixigo's page for today's run. Other sites often differ. The sites agree on Dindigul, Chengalpattu, Kanchipuram, Tiruttani, Guntakal, Mantralayam Road, Shahabad, Kalaburagi and Thane.
- **Side of the platform**: inferred, in `realSideGuess`. `ourSide` is always -1 because the engine keeps the opposite line at +5.3 m.
- **Names seen in local script on a page**: Madurai, Melmaruvathur, Chengalpattu, Guntakal, Mantralayam Road, Raichur. The rest, and all passing stations, are standard spellings written by us. We saw no photo of the boards. Tamil Nadu order is Tamil, Hindi, English.
- **Urdu**: only Raichur's Urdu name was seen, and only on a website, so we cannot say that it is on the board.
- **Not verified**: roof type, footbridges, building style, platform length (except Villupuram: 600 m and 550 m).

## Sources
- Order: https://etrain.info/train/22102/schedule , https://etrain.info/train/Ltt-Mdu-Sf-Exp-22101/schedule , https://www.easemytrip.com/railways/train-coach/22102/ , https://www.easemytrip.com/railways/train-coach/22101/ , https://trainman.in/train/22102 , https://www.ixigo.com/trains/22102
- Vehicles: https://en.wikipedia.org/wiki/LHB_coach , https://en.wikipedia.org/wiki/WAP7 , https://en.wikipedia.org/wiki/Lokmanya_Tilak_Terminus%E2%80%93Madurai_Express , https://rcf.indianrailways.gov.in/uploads/ERLWSLRDJAN2301.PDF
- Distances: https://sr.indianrailways.gov.in/cris//uploads/files/1748432253622-System%20Map%202025%20Signed.pdf , https://indiarailinfo.com/train/pdf/madurai-mumbai-ltt-weekly-sf-express-22102/1009/76/72
- Chord line speed: https://ground.news/article/trains-to-run-faster-on-villupuram-tiruchi-chord-line-as-railways-decides-to-increase-maximum-speed-to-130-kmph
- Arakkonam single line: https://deccanchronicle.com/southern-states/tamil-nadu/indian-railways-approves-arakkonam-chengalpattu-doubling-to-boost-chennai-suburban-rail-network-1957738
- Guntakal lines: https://en.wikipedia.org/wiki/Guntakal%E2%80%93Renigunta_section , https://theprint.in/india/south-coast-railway-achieves-full-automatic-block-signalling-for-guntakal-raichur-section/3074894/
- Raichur to Wadi: https://swarajyamag.com/amp/story/infrastructure%2Findian-railways-clears-rs-220-crore-electric-traction-upgradation-project-on-south-central-railways-wadi-raichur-section
- Wadi to Daund: https://www.freepressjournal.in/amp/mumbai/central-railway-increases-train-speeds-on-daund-solapur-wadi-section-reducing-travel-time-and-boosting-efficiency
- Ghat: https://en.wikipedia.org/wiki/Monkey_Hill_railway_station , https://theprint.in/india/goods-train-descends-khandala-ghat-at-excessive-speed-probe-ordered/2865090
- Zone change: https://en.wikipedia.org/wiki/Guntakal_railway_division
