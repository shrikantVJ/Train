# Geography of 22102, Madurai to Mumbai LTT

Files: `data/source/route22102/geography.json` (532 features), `data/source/route22102/biomes.json` (54 spans), `public/data/facts_22102.json` (80 captions), `src/world/biomes.ts` (values set for late December).

## How to read geography.json
- `lat`,`lon` is the true place of the thing (for off-line things) or the centre on the rails (for bridges, tunnels, crossings). `kmFromOrigin` is TIMETABLE km. Prefer lat/lon and project on the rails.
- `lengthM` runs along the line. The feature is centred on its km. `side` -1 left, +1 right, 0 across. `offsetM` is the distance from the rails to the CENTRE.
- `params` names match the world code: hills `height`,`radius`,`rock`,`shape`; lakes `width` (across); cuttings `depth`; banks and viaducts `height`; bridges `kind`,`spanM`,`spans`,`pierHeightM`; rivers `dry`.
- A river that runs ALONG the line is type `lake` with `params.river=1`, so nobody builds a bridge for it. If `dry=1`, draw sand with thin channels.
- `asset`/`node` point at the kits. `artistic=1` marks village shrines put in for character. `typical=1` marks level crossings at usual spacing, not surveyed ones.
- Works closer than 340 m and monuments closer than 230 m to the rails were pushed out to that distance so models clear the track; their lat/lon is untouched.
- `popChecked=1` means the population was read on the cited page. 0 means it was recalled from the 2011 census and not checked.

## What is solid and what is not
| Item | Basis |
|---|---|
| Vaigai, Ponnaiyar, Palar, Tungabhadra, Papagni bridge places | Surveyed or mapped coordinates (IWAI waterway reports, Wikimapia). All five fall within 18 m of the open rail alignment |
| Vaigai 343 m, Tungabhadra 1,237 m on 58 spans, Krishna 1,175 m on 36 spans | Published lengths. The Tungabhadra and Krishna figures are for the first bridges; bank points of the present Tungabhadra bridge are about 1,120 m apart |
| Kaveri about 600 m, Kollidam about 900 m | News report on the second-line bridges; exact banks estimated |
| Cheyyeru and Papagni lengths | Read from mast numbers on South Central Railway cable diagrams, plus or minus 100 m |
| Daund to Kalaburagi waterways | Chainages from an ADB environmental report; sizes estimated |
| Penna and Krishna places | Natural Earth river lines crossed with the rails, plus or minus 1 km |
| Other rivers | Known from general geography, place and size estimated |
| Bhor Ghat | Sourced: 25 old tunnels, near 4,000 yards in all, longest 435 and 341 yards; eight viaducts, 2,961 ft in all; tunnel 26 from Monkey Hill to Khandala (2,304 m in one source, 2.6 km in another); 1 in 37. The position of each old tunnel and viaduct, and most lengths, are ours |
| Parsik tunnel | 1,317 m, coordinates sourced. Old fast line, now the 5th line; that 22102 uses it is likely, not proven |
| National highway crossings | Computed from an MIT-licensed highway map; lanes estimated |
| Numbered level crossings, Renigunta to Raichur | Railway diagrams; some may since be underpasses |
| Hills | Place known, height and width mostly estimated |

Single track: Chengalpattu to Arakkonam is still one line. Its doubling was approved only in May 2026 (newsonair.gov.in, 19 May 2026; the report calls it a doubling, so one line today is inferred). The world should not show the second track at d = +5.3 between Chengalpattu (km 441) and Arakkonam (km 509).

## The ride in late December
| km | Biome | From the window |
|---|---|---|
| 0-62 | tn_dry_plain | Vaigai sand, betel gardens at Sholavandan, coconut. Palani hills left, Sirumalai right. |
| 70-153 | tn_dry_plain | Red soil greened by the north-east monsoon, granite knolls, palmyra. Sunset about 18:05, near Manapparai, almost straight behind the train (our estimate) |
| 165-193 | tn_delta_paddy | Rockfort and Srirangam left, both rivers, then flat wet paddy and banana with the Kollidam to the right |
| 193-335 | tn_dry_plain, tn_coast_plain | Cement works at Dalmiapuram and Ariyalur, cotton and maize, then Villupuram cane and paddy |
| 341-577 | tn_coast_plain, palar_lakes | Full tanks after the monsoon, low granite hills. Madurantakam left, Kolavai right, Palar left, Nagari escarpment right |
| 585-702 | seshachalam | Forest and red quartzite scarps: Tirumala and Seshachalam left, Velikonda right. Mango, banana and papaya on the flat |
| 711-888 | rayalaseema, black_cotton | Dry red land, stone fences, groundnut fields already lifted. Power station and gorge to the right, Gooty fort left |
| 896-940 | black_cotton | Dark, open and treeless. Cotton half picked |
| 946-1084 | raichur_boulder | Tors and balanced boulders, two great rivers |
| 1084-1206 | deccan_limestone | Flat grey slabs, quarries, ripening tur to the horizon |
| 1206-1366 | deccan_plateau | Basalt swells, green rabi jowar, scattered neem |
| 1366-1512 | bhima_sugarcane | Tall cane, mills steaming, banana near Jeur, Ujani water and winter birds |
| 1512-1594 | urban, deccan_plateau | Pune, then the Maval valley with flat-topped forts |
| 1600-1622 | ghats | Tunnels and viaducts. Khopoli lights far below on the left, Rajmachi across the valley on the right. Grass is gold, trees still green |
| 1627-1655 | konkan | Rice stubble, teak, Matheran wall on the left, Ulhas on the right |
| 1655-1709 | mumbai_urban | Apartment walls, Parsik hill and tunnel, creek mangroves |

Soil and crop order follows general knowledge of the districts, helped by the ICAR-CRIDA bulletin of 22 Dec 2025 (paddy, cotton, maize and banana standing in Tamil Nadu; mango coming into flower in Andhra Pradesh; irrigated wheat and sorghum in Madhya Maharashtra): https://icar-crida.res.in/WDU/Dec_2025/NAAS-Bulletin-22-December-2025.pdf
Biome borders are placed by eye to about 5 km. Mango has no model of its own, so `tamarind` stands in for it in the seshachalam mix.

## Captions
Each caption in facts_22102.json was written from the page in its `source`. `side` 0 means both sides or the line itself. Distances are timetable km.
Sources are cited per item in both JSON files. Rail alignment used for projection: INDIAN_RAILWAYS.geojson, datta07/INDIAN-SHAPEFILES (MIT); station points: datameet/railways (CC0).
