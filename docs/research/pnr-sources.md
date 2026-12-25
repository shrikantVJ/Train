# PNR lookup: which sources may a third party use?

Checked 25 Dec 2026 by reading public pages and search results. No account was made, no endpoint was called and no PNR was entered anywhere. This is a reading of terms, not legal advice.

## Recommendation
**Keep PNR lookup off and use manual coach and berth entry, which works now. Ask CRIS or IRCTC in writing for permission before switching any lookup on.** We found no public programme, form or price from either that offers PNR lookup to a site like this.

A PNR opens someone's journey and, at many sources, the status of every passenger on the ticket. Sending it to a company that names no permission from the railway is a risk we should not take for a seat number the passenger can read off the ticket.

## Survey
| Source | Official? | Third-party use | Price | Verdict |
|---|---|---|---|---|
| indianrail.gov.in PNR enquiry, RailOne, RailConnect | Yes | Made for people. The enquiry page text we could read states no terms for automated use, which is not permission | Free to a person | The passenger may use it. The app must not read it |
| 139, by call or SMS | Yes | Made for people | Not checked | Same |
| CRIS agreement | Yes | We found no public form, price or terms | Ask | **The proper route** |
| IRCTC partner agreement (booking companies such as RailYatri have one) | Yes | By contract, for selling tickets. We did not find a PNR-only product | Not found for PNR | Ask in the same letter |
| IRCTC affiliate scheme (July to December 2024 document) | Yes | For promoting tour packages. The document does not mention PNR or any API | ₹25,000 plus GST for each integration, minimum turnover applies | Does not fit |
| RailRadar API, `GET /v1/pnr/{pnr}` | No. Says it is not linked to Indian Railways, CRIS or IRCTC | Terms let you show API data in your own app and forbid resale. They do not mention PNR. Its docs say reservation data comes from "third-party public sources that RailRadar does not own" | Free 500 requests a month; paid from ₹999 for 30,000 plus GST (see live-sources.md) | Clearest private terms, but no right to PNR data is shown. Not approved |
| irctc.dev | No link stated | Terms not read. Data source not named | 10,000 free credits, then ₹99 for 100,000 | Not approved |
| RailKit (was irctc-connect) | No link stated | The ISC licence covers the code, not the data. Source not named | Not stated on the page read | Not approved |
| ixigo, RailYatri, trainman, Paytm, MakeMyTrip pages | No | Made for people. No PNR API terms found | None | Do not read them from the app |

## What to ask CRIS or IRCTC
1. May a free site look up coach and berth for a PNR that its holder types, with their consent?
2. Through which interface, at what price, and with what limits?
3. What may be shown, and must anything be kept or deleted?

## If permission comes
- Write a `PnrProvider` (`src/pnr/index.ts`) and add it to `providers`. The seat screen then shows the PNR box by itself and names the source before anyone types.
- The key and the call belong on a small server, never in the page. The server must not log the number.
- Return only train, date, coach and berth. Drop names, ages, fares and other passengers.
- Send the PNR in the request body where the source allows it. An address with a PNR in it ends up in logs.
- Until then the app does not show a PNR box at all, so nobody types one for nothing. `tests/ui/ui.test.ts` checks that no lookup can send, log or store the number.

## Sources
- https://indianrail.gov.in/enquiry/PNR/PnrEnquiry.jsp?locale=en
- https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc202686945401.pdf (official channels)
- https://irctc.com/assets/images/Affiliate_EOI_Doc_July_Dec_24.pdf
- https://www.business-standard.com/article/pti-stories/railyatri-integrates-with-irctc-119070100876_1.html (seen in search results only)
- https://railradar.in/docs and https://railradar.in/terms
- https://irctc.dev/
- https://socket.dev/npm/package/irctc-connect
