// Writes <dir>/version.json: for every hosted file its content number and size. The offline worker (public/sw.js) uses it to fetch only what changed; the app uses it to say how much a ride downloads.
// Run LAST, after vite build and tools/site.mjs. Usage: node tools/version.mjs dist
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const dir = process.argv[2] ?? 'dist', files = {}, skip = new Set(['version.json', 'sw.js', '.nojekyll', 'index.html', 'README.md', 'CNAME']);
const walk = (d) => { for (const f of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) { const p = path.join(d, f.name), k = path.relative(dir, p).split(path.sep).join('/'); if (f.name.startsWith('.git') || skip.has(k)) continue; if (f.isDirectory()) walk(p); else { const b = fs.readFileSync(p); files[k] = [createHash('sha256').update(b).digest('hex').slice(0, 10), b.length]; } } }; walk(dir);
/** small things the map needs before anyone picks a train */
const shell = ['manifest.webmanifest', 'data/india.bin.gz', 'data/detailed.json', 'data/cities.json', ...Object.keys(files).filter((f) => f.startsWith('icons/'))].filter((f) => files[f]), html = fs.readFileSync(`${dir}/index.html`);
const build = createHash('sha256').update(html).update(JSON.stringify(files)).digest('hex').slice(0, 10); fs.writeFileSync(`${dir}/version.json`, JSON.stringify({ build, shell, files })); console.log('version', build, Object.keys(files).length, 'files', (Object.values(files).reduce((a, f) => a + f[1], 0) / 1e6).toFixed(0), 'MB');
