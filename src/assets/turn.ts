/**
 * Work that can wait takes turns: after each picture a fixed few milliseconds go to whoever stands in line, one step at a time.
 * The share never grows on a slow phone; the work then simply takes longer. Before the first picture everybody goes at once.
 */
const line: (() => void)[] = []; let gated = false, budget = 6, spent = 0, since = 0, armed = false, stuck: ReturnType<typeof setTimeout> | null = null;
let post: (f: () => void) => void = (f) => void setTimeout(f, 0);
if (typeof MessageChannel !== 'undefined' && typeof document !== 'undefined') { const c = new MessageChannel(), q: (() => void)[] = []; c.port1.onmessage = () => q.shift()?.(); post = (f) => { q.push(f); c.port2.postMessage(0); }; }
/** The step just released runs right after this returns, so its cost shows when the next message arrives. */
function step() { armed = false; const now = performance.now(); if (since) { spent += now - since; since = 0; } if (!line.length) return; if (gated && spent >= budget) { guard(); return; } since = performance.now(); line.shift()!(); arm(); }
function arm() { if (!armed) { armed = true; post(step); } }
/** Wait for a turn. Call between pieces of work of a few milliseconds. */
export const turn = (): Promise<void> => new Promise((go) => { line.push(go); if (!gated) arm(); else guard(); });
/** No picture for a while (another screen is up, or the tab rests): the line still moves, slowly. */
function guard() { if (!stuck) stuck = setTimeout(() => { stuck = null; if (line.length) { spent = 0; arm(); } }, 400); }
/** After a picture: the line moves on. */
export function newTurns(ms: number) { if (navigator.webdriver) return; /* automated screenshots draw one picture a second and want the whole world */ gated = true; budget = ms; spent = 0; if (line.length) arm(); }
/** No pictures for now: everyone at once. */
export function openTurns() { gated = false; if (line.length) arm(); }
/** True once pictures are being drawn for a person: heavy one-off work must then be spread out. */
export const riding = () => gated && !navigator.webdriver;
export const inLine = () => line.length;
