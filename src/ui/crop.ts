/** Largest centred box of a ratio inside w x h; ratio 0 keeps everything. */
export function crop(w: number, h: number, ratio: number) { if (!ratio) return { x: 0, y: 0, w, h }; const cw = Math.min(w, h * ratio), ch = cw / ratio; return { x: (w - cw) / 2, y: (h - ch) / 2, w: cw, h: ch }; }
