import type { Bus, Events } from './contracts';

/** Small typed event bus. A failing listener never breaks the frame loop. */
export function createBus(): Bus {
  const map = new Map<keyof Events, Set<(e: never) => void>>();
  return {
    on(k, f) { let set = map.get(k); if (!set) map.set(k, (set = new Set())); set.add(f as never); return () => { set!.delete(f as never); }; },
    emit(k, e) { map.get(k)?.forEach((f) => { try { (f as (x: typeof e) => void)(e); } catch (err) { console.error(`[bus:${String(k)}]`, err); } }); },
  };
}
