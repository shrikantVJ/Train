/** What to do once the next ride has loaded: which seat to take, and what to tell the person. In memory for that one boarding only. */
export interface Intent { train: string; coach?: string; berth?: number; say?: string }
let next: Intent | null = null;
export function giveIntent(i: Intent) { next = i; }
export function takeIntent(train: string): Intent | null { const i = next; next = null; return i && i.train === train ? i : null; }
/** Where the ticket says you get off, to offer it first for the alarm. In memory only. */
let off: { train: string; code: string } | null = null;
export const setGetOff = (train: string, code: string | null) => { off = code ? { train, code } : null; };
export const getOff = (train: string) => (off?.train === train ? off.code : null);
