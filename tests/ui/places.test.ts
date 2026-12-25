import fs from 'node:fs'; import zlib from 'node:zlib'; import { beforeAll, describe, expect, it } from 'vitest';
import { Network } from '../../src/data/network'; import { Directory, plain, score } from '../../src/ui/places';
let d: Directory, n: Network; beforeAll(() => { const b = zlib.gunzipSync(fs.readFileSync('public/data/india.bin.gz')); n = new Network(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer); d = new Directory(n); });
describe('search', () => {
  it('reads codes as station names', () => { expect(d.name('MDU')).toContain('Madurai'); expect(d.places('mdu')[0].label).toContain('Madurai'); expect(d.short('MDU')).toBe('Madurai'); });
  it('finds cities by today’s name and the old one', () => { for (const q of ['mumbai', 'bombay']) expect(d.places(q)[0].label).toBe('Mumbai'); expect(d.places('trichy')[0].label).toContain('Tiruch'); expect(d.places('bengaluru')[0].st.length).toBeGreaterThan(1); });
  it('finds trains by number, name and city', () => { expect(d.trains('22102')[0].no).toBe('22102'); expect(d.trains('punjab mail').some((t) => t.no === '12137')).toBe(true); expect(d.trains('zzzz')).toEqual([]); });
  it('lists direct trains in the right direction only', () => { const a = d.byCode('MDU')!, b = d.places('mumbai')[0], r = d.between(a, b, 900, 999); expect(r.some((c) => c.t.no === '22102')).toBe(true); expect(d.between(b, a, 900, 999).some((c) => c.t.no === '22102')).toBe(false); for (const c of r) expect(c.to!).toBeGreaterThan(c.at); });
  it('puts the next train first', () => { const w = d.at(d.byCode('MDU')!, 960).map((c) => (((c.at - 960) % 1440) + 1440) % 1440); expect(w).toEqual([...w].sort((x, y) => x - y)); });
  it('finds the closest station', () => { expect(d.near(9.919, 78.11)[0].place.label).toContain('Madurai'); });
  it('scores phrases above words', () => { expect(score(plain('Madurai Jn'), 'mad')).toBe(3); expect(score('new delhi', 'delhi')).toBe(2); expect(score('nagpur', 'delhi')).toBe(0); });
});
