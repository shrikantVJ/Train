/** A cache that forgets: what nobody asked for lately is held only as long as someone else still uses it, so model files are freed once they are taken apart. */
export class Shelf<T extends object> {
  private m = new Map<string, { p: Promise<T> | null; w: WeakRef<T> | null; used: number }>();
  constructor(private keepMs = 20000) {}
  get(key: string, make: () => Promise<T>): Promise<T> {
    const now = performance.now(), e = this.m.get(key); if (e) { e.used = now; if (e.p) return e.p; const v = e.w?.deref(); if (v) return (e.p = Promise.resolve(v)); }
    const n = { p: make(), w: null as WeakRef<T> | null, used: now }; this.m.set(key, n); n.p.then((v) => { n.w = new WeakRef(v); n.used = performance.now(); }, () => {}); return n.p;
  }
  /** Failed loads stay on record, so a missing file is asked for once. */
  tend(now = performance.now()) { for (const e of this.m.values()) if (e.p && e.w && now - e.used > this.keepMs) e.p = null; }
  get held() { let n = 0; for (const e of this.m.values()) if (e.p) n++; return n; }
}
