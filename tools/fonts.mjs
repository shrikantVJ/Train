// Copies the OFL font subsets used on station boards from @fontsource packages to public/fonts. Usage: node tools/fonts.mjs
import fs from 'node:fs';
const F = { latin: ['noto-sans', 'latin'], deva: ['noto-sans-devanagari', 'devanagari'], taml: ['noto-sans-tamil', 'tamil'], telu: ['noto-sans-telugu', 'telugu'], knda: ['noto-sans-kannada', 'kannada'] };
fs.mkdirSync('public/fonts', { recursive: true });
for (const [id, [pkg, sub]] of Object.entries(F)) { fs.copyFileSync(`node_modules/@fontsource/${pkg}/files/${pkg}-${sub}-700-normal.woff2`, `public/fonts/${id}.woff2`); console.log(id, fs.statSync(`public/fonts/${id}.woff2`).size); }
fs.writeFileSync('public/fonts/LICENSE.txt', 'Noto Sans (Latin, Devanagari, Tamil, Telugu, Kannada) by Google, SIL Open Font License 1.1, https://openfontlicense.org. Packaged by Fontsource.\n');
