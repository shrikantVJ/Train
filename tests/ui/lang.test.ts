import { execFileSync } from 'node:child_process'; import { describe, expect, it } from 'vitest'; import { pickLang, TABLES } from '../../src/ui/i18n';
const holes = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort().join();
describe('languages', () => {
  it('follow the phone, else English', () => { expect(pickLang(['mr-IN', 'en'])).toBe('mr'); expect(pickLang(['bn-IN', 'hi'])).toBe('hi'); expect(pickLang(['fr'])).toBe('en'); expect(pickLang([])).toBe('en'); });
  it('have the same lines, with the same places to fill', () => { const k = Object.keys(TABLES.hi); for (const [l, t] of Object.entries(TABLES)) { expect(Object.keys(t), l).toEqual(k); for (const [e, x] of Object.entries(t)) { expect(holes(x), `${l}: ${e}`).toBe(holes(e)); expect(x.trim(), e).toBe(x); expect(x, e).not.toMatch(/ [-–—] (?!\{b)|[—–]|[\u{1F300}-\u{1FAFF}]/u); } } });
  it('cover the interface, but for the lists of sources', () => { const miss = execFileSync('node', ['tools/strings.mjs', 'hi'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim().split('\n').filter((l) => !/Rail alignment|DataMeet|Along 22102|three\.js|WEBGL|^share$/.test(l)); expect(miss).toEqual([]); });
  it('keep the word for Estimated', () => { for (const t of Object.values(TABLES)) for (const k of ['Estimated', 'Estimated.', 'Estimated position']) expect(t[k]).toBeTruthy(); });
});
