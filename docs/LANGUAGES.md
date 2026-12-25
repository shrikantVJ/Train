# Languages of the interface

English, Hindi, Marathi and Tamil. The phone's own language decides, and the globe button (map) or More, Language (ride) changes it.

**The Hindi, Marathi and Tamil lines are machine drafts of 25 December 2026. None has been read by a native speaker yet. Please have all three checked before calling them finished.** Look first at: the alarm screens, the ticket screen, berth names, and how "Estimated" reads.

- Tables: `src/ui/lang/hi.ts`, `mr.ts`, `ta.ts`. The English sentence is the key. A line that is missing shows in English.
- In code: `tr('Leaves at {t}', { t: '16:00' })`. Keep the names in curly brackets as they are.
- What is still missing: `node tools/strings.mjs hi` (or `mr`, `ta`). Only the lists of data sources stay in English on purpose.
- `tests/ui/lang.test.ts` checks that every table has the same lines and the same placeholders.
- Station names, train names and the notes along the way are not translated. Station boards in the 3D world have their own three scripts from the route data.
- Script fonts come from the phone (Noto on Android). The app downloads none for the interface.
