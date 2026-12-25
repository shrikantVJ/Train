/** Honest progress: files done over files expected. The expected number is what this device needed last time, so the bar does not rush and then stick. */
export function progressOf(done: number, total: number, expected: number, before: number): number { return Math.max(before, Math.min(0.98, done / Math.max(expected, total, 1))); }
