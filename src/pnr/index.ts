/**
 * Seat lookup by PNR. NO PROVIDER IS SWITCHED ON: see docs/research/pnr-sources.md.
 *
 * Privacy rules for anything added here. A PNR opens a person's journey, so it
 *  - stays in memory for the length of one lookup and is never logged, stored or put in a page address;
 *  - goes only to a provider that is approved, switched on and named on screen before the person types;
 *  - never appears in an error text.
 */
export interface PnrSeat { train: string; /** YYYY-MM-DD of departure */ date: string; coach: string; berth: number }
export interface PnrProvider { readonly id: string; /** named on screen before anyone types a PNR */ readonly label: string; available(): boolean; lookup(pnr: string): Promise<PnrSeat | null> }
export type PnrResult = { ok: true; seat: PnrSeat } | { ok: false; reason: 'format' | 'no-provider' | 'not-found' | 'failed' };

/** Approved sources go here, once an agreement exists. Empty on purpose. */
export const providers: PnrProvider[] = [];
export const activeProvider = (list: readonly PnrProvider[] = providers): PnrProvider | null => list.find((p) => p.available()) ?? null;

/** Checked on the device only. Spaces and dashes are how people read a ticket aloud, so they are allowed. Null when it is not ten digits. */
export function cleanPnr(raw: string): string | null { const d = raw.replace(/[\s-]/g, ''); return /^[0-9]{10}$/.test(d) ? d : null; }

export async function lookupPnr(raw: string, list: readonly PnrProvider[] = providers): Promise<PnrResult> {
  const pnr = cleanPnr(raw); if (!pnr) return { ok: false, reason: 'format' };
  const p = activeProvider(list); if (!p) return { ok: false, reason: 'no-provider' };
  try { const seat = await p.lookup(pnr); return seat ? { ok: true, seat } : { ok: false, reason: 'not-found' }; }
  catch { return { ok: false, reason: 'failed' }; } // the error may quote the PNR, so it is dropped rather than logged
}

export const PNR_TEXT = {
  off: 'PNR lookup is off: it needs an approved railway source, and we have none yet.',
  format: 'A PNR has exactly 10 digits.', 'no-provider': 'PNR lookup is off. Pick your coach and berth instead.', 'not-found': 'No booking came back for that PNR.', failed: 'The lookup did not work. Pick your coach and berth instead.',
} as const;
