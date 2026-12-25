# Live running status: what we may use

Checked 25 Dec 2026 by reading public pages. No account was made and no data endpoint was called. This is a reading of terms, not legal advice.

## Answer
1. **On the train, use the phone's own GPS.** Free, exact, no permission from anyone. Already in `src/sim/providers/gps.ts`.
2. **For a train you are not on, sign up for RailRadar** (railradar.in). It is the only source found with public documents, a free key, written prices and terms that allow showing the data in your own site.
3. **Show "Estimated" at all other times.** The timetable plus usual delays (`avgDelayMin` in `timetable.json`) is a fair guess.

Do not read NTES, ixigo, RailYatri, etrain, erail or trainradar.co.in from the app.

## Survey
| Source | Official? | Reuse allowed? | Key, price, limit | From a web page? |
|---|---|---|---|---|
| NTES site and app, RailOne, 139 (SMS `SPOT 22102`) | Yes, by CRIS for Indian Railways | No developer programme found. In 2012 CRIS said its APIs would not be opened soon; a 2015 developer thread says that had not changed and that the enquiry site bars sharing the data in structured form | None offered | No. People can read it; an app should not |
| CRIS direct agreement | Yes | Only by contract. We found no public form, price or terms | Ask CRIS | Not known |
| data.gov.in "Train Time Table" | Yes | Timetable only, no live status. Licence not shown on the page we could read | Site account for API | Not needed, we ship open timetable data |
| **RailRadar API** | No, says it is not linked to Indian Railways, CRIS or IRCTC | Yes, show it in your own apps and sites. No resale, bulk redistribution or competing data service. Free plan is for non-commercial use | Free: 500 requests a month, 30 a minute. Paid: ₹999 for 30,000, ₹2,999 for 100,000, ₹6,999 for 250,000, all a month plus GST | Its docs say browser code can read its limit headers across sites, so calls from a page seem supported. Not tested. Terms say keep the key secret |
| RailCore | No | Terms are on a separate page we did not read | Free: 500 a month, 100 a day. Paid from ₹699 for 40,000 | Not stated. Does not name its data source |
| irctc.dev | No, though it calls itself "IRCTC API" | Terms not read | 10,000 free credits, then ₹99 for 100,000 | Not stated. Does not name its data source |
| RapidAPI "IRCTC" (irctc1) | Not shown | Not shown | The pricing page gave us no figures | A RapidAPI key should not sit in a page |
| RailKit (was irctc-connect) | No | Library is ISC licensed. That does not cover the data | Key needed, price not stated | Made for servers |
| Apify scrapers | No | They copy erail.in and runningstatus.in. That does not give you a right to the data | About $0.10 a lookup | Avoid |
| Where is My Train (Google) | No | No public API found | None | No |
| ixigo, RailYatri, etrain, confirmtkt | No | Made for people to read. No API terms found | None | No |

RailRadar says its positions come from anonymous GPS shared by its users on board, checked against the route. For a weekly train like 22102 there may be nobody sharing, so expect gaps.

## Recommended adapter: RailRadar
Request: `GET https://api.railradar.in/v1/trains/{number}/live?date=YYYY-MM-DD`, header `Authorization: Bearer <key>` (an `X-Api-Key` header also works).
Useful fields: `data.isLive`, `data.trackingMode`, `data.delayMinutes`, `data.lastUpdatedAt`, `data.nextHalt`, and `data.currentLocation` with `stationCode`, `distanceFromOriginKm`, `distanceFromLastStationKm`, `speedKmh`. The current position has no lat and lon.
Errors: 401 key, 404 `TRAIN_NOT_FOUND`, 422 `TRAIN_NOT_RUNNING` (not that day), 429 over the limit.

Settings for our generic adapter (`src/sim/providers/http.ts`, stored in `localStorage` as `khidki.http`):
```json
{ "enabled": true, "label": "RailRadar", "url": "https://api.railradar.in/v1/trains/{no}/live?date={date}", "key": "YOUR_KEY",
  "headers": { "Authorization": "Bearer {key}" }, "everySec": 300,
  "map": { "delayMin": "data.delayMinutes", "asOf": "data.lastUpdatedAt", "speedKmh": "data.currentLocation.speedKmh", "station": "data.currentLocation.stationCode" } }
```
- One full ride is 28.5 hours. Every 5 minutes is about 342 requests, inside the free 500. Every 2 minutes is about 855, which is over.
- **Accept a fix only when `data.isLive` is true.** Otherwise the answer may itself be an estimate, and we would label it "reported". The adapter does not check this yet.
- Personal use: your own key in your own browser. **Public site: put the key on a small server** that calls RailRadar and passes on only what the screen needs. Anyone can read a key inside a page.
- If Khidki earns money or is shown for the agency, the free plan does not fit. Take a paid plan and ask contact@railradar.in to confirm commercial use in writing.

What the site owner has to do: sign up at railradar.in, make a key, and enter it in the app's settings himself.

## 22102 on 25 Dec 2026, as seen once on a public page
Read at about 19:15 IST on ixigo's running status page, which said it was 46 minutes old. A person can enter this in the app as "arrived at Tiruchchirappalli".
| Station | Actual | Timetable |
|---|---|---|
| Madurai, departed | 16:02 | 16:00 |
| Dindigul, arrived / departed | 17:06 / 17:11 | 16:55 / 17:00 |
| Tiruchchirappalli, arrived | 18:14, platform 1 | 18:25 |

## Sources
- RailRadar: https://railradar.in/docs , https://railradar.in/docs/live-train-status , https://railradar.in/docs/rate-limits , https://railradar.in/pricing , https://railradar.in/terms
- RailCore: https://railcore.tech/developers/irctc-api
- irctc.dev: https://irctc.dev/
- RailKit: https://socket.dev/npm/package/irctc-connect
- RapidAPI: https://rapidapi.com/IRCTCAPI/api/irctc1/pricing
- Apify: https://apify.com/jungle_synthesizer/indian-railways-timetable-scraper
- NTES: https://en.wikipedia.org/wiki/National_Train_Enquiry_System
- Official ways to check a train: https://www.india.com/news/india/indian-railways-how-to-check-train-live-running-status-online-using-ntes-railone-apps-ivrs-and-sms-methods-8084637/
- CRIS and open data, 2012 to 2015: https://groups.google.com/g/datameet/c/UITeGvlaYWc
- data.gov.in: https://www.data.gov.in/catalog/indian-railways-train-time-table
- Where is My Train: https://en.wikipedia.org/wiki/Where_Is_My_Train
- Today's running and usual delays: https://www.ixigo.com/trains/22102/running-status , https://etrain.info/train/Mdu-Ltt-Sf-Exp-22102/history
