/** Sanity checks for the sun, moon and stars: npx vite-node dev/sky.check.ts  (or any TS runner) */
import { heavens } from '../src/world/sky/astro';
for (const t of ['06:31', '12:15', '16:00', '17:00', '17:59', '18:15', '18:30', '18:45', '19:00', '20:00', '22:00', '25:00']) { const h = heavens(Date.parse('2026-12-25T00:00:00+05:30') + (Number(t.slice(0, 2)) * 60 + Number(t.slice(3))) * 60000, 10.9, 78.7); console.log(t, Object.entries(h).map(([k, v]) => `${k} ${v.toFixed(2)}`).join('  ')); }
