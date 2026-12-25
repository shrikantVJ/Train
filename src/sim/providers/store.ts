import type { SimFix } from '../index';
/** Fixes are remembered per run on this device only, so a reload keeps the correction. Nothing is sent anywhere. */
const key = (no: string, runDate: string) => `khidki.fix.${no}.${runDate}`, KEEP = 12;
const box = (): Storage | null => { try { return globalThis.localStorage ?? null; } catch { return null; } };
export function loadFixes(no: string, runDate: string): SimFix[] { try { const a = JSON.parse(box()?.getItem(key(no, runDate)) ?? '[]'); return Array.isArray(a) ? a.filter((f) => f && Number.isFinite(f.asOfMs) && ['gps', 'user', 'reported'].includes(f.source)).sort((x, y) => x.asOfMs - y.asOfMs) : []; } catch { return []; } }
/** User fixes are all kept (last 12); of GPS and reported fixes only the newest. */
export function saveFix(no: string, runDate: string, f: SimFix): void { try { const a = loadFixes(no, runDate).filter((x) => x.source === 'user' || x.source !== f.source); a.push(f); box()?.setItem(key(no, runDate), JSON.stringify(a.slice(-KEEP))); } catch { /* storage full or blocked: the fix still works until reload */ } }
export function clearFixes(no: string, runDate: string): void { try { box()?.removeItem(key(no, runDate)); } catch { /* nothing stored */ } }
