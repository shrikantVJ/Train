# Installing, keeping rides, and updates

- `public/sw.js` is the offline worker. `src/ui/offline.ts` knows which files a ride needs. `src/ui/keep.ts` is the screen.
- **Publishing: run `node tools/version.mjs dist` as the last step of every build** (after `tools/site.mjs`). It writes `dist/version.json`: a content number and a size for every file. The worker fetches a file again only when its number changed, and the app reads sizes from it. If the step is forgotten nothing breaks: every file is then asked from the network first, and the app hides sizes and saving.
- Nobody stays on an old build: the page is always asked from the network first and the kept copy opens only when no answer comes within 4 seconds. The new page is then fetched in the background for the next open. `sw.js` itself is never kept (`updateViaCache: 'none'`).
- A page is kept for offline use only after all of its own scripts are kept, so a half-finished update cannot open.
- To switch the worker off for everyone: publish a `sw.js` that only calls `self.registration.unregister()`.
- The worker runs in the built app only, not on the development server and not in the one-file build.
- Test: `tests/ui/flows/offline.mjs` (first visit, second visit, save, no signal, new build, no signal after the new build).
- Checked on 25 December 2026 with a hosted copy: 22102 saved at the light setting (41 MB), then opened with the line cut and nothing missing. One place on the ride opened 27.5 MB of files, so the app says "up to".
