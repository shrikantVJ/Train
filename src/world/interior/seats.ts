/**
 * Where a passenger's eyes are, for every seat of the coaches that are not berth coaches. Vehicle frame: +X front, +Y up from rail top, +Z right.
 * The camera, the tray tables, the neighbours and the interior all read this one table, so they cannot disagree.
 *   seatView('int_chair', 24)  ->  { x, y, z, side, facing, bay, row, window }
 * Row pitch, numbering order and which half faces which way are typical for this stock, not one coach's chart (approx).
 */
export type SeatInterior = 'int_chair' | 'int_emu';
export interface SeatView {
  number: number; /** eye point, metres */ x: number; y: number; z: number; /** nearest window: -1 left, 1 right */ side: -1 | 1; /** 1 looks to the front of the coach, -1 to the rear */ facing: -1 | 1;
  /** window counted from the rear, from 1; same count as `Layout` */ bay: number; row: number; /** sits right at the glass */ window: boolean; /** first look, degrees between straight ahead and straight out of the window */ look: number; /** seat cushion centre */ seat: { x: number; y: number; z: number };
}
export const FLOOR = 1.303;
/** LHB AC chair car: 16 rows, 3 seats on the left and 2 on the right, all facing the middle of the coach. Row 16 has only the three on the left, which makes 78. */
export const CHAIR = { rows: 16, pitch: 1.0, x0: -7.72, left: [-1.29, -0.81, -0.33], right: [1.29, 0.81], seatW: 0.46, cushionY: 0.46, eyeY: 1.17, bays: 10, bayPitch: 1.84, firstX: -8.28 } as const;
/** Suburban trailer: facing steel benches of three on both sides of a wide aisle, four doorways a side. 13 windows and 4 doorways share one 1.2575 m grid. */
export const EMU = { step: 1.2575, half: 1.76, doors: [-7.545, -2.515, 2.515, 7.545], doorW: 1.26, bench: 1.17, place: 0.39, seatY: 0.465, eyeY: 1.15, bays: 15, firstX: -8.8025 } as const;
export interface Bench { /** back rest plane */ x: number; facing: -1 | 1; side: -1 | 1; row: number }
/** Back planes of every bench: two facing pairs between doorways, one pair at each end of the car. */
export const EMU_BENCHES: readonly Bench[] = (() => {
  const xs: [number, -1 | 1][] = [[-9.98, 1], [-8.21, -1]]; for (const c of [-5.03, 0, 5.03]) xs.push([c - 1.85, 1], [c - 0.03, -1], [c + 0.03, 1], [c + 1.85, -1]); xs.push([8.21, 1], [9.98, -1]);
  return xs.flatMap(([x, facing], row) => ([-1, 1] as const).map((side) => ({ x, facing, side, row })));
})();
export const seatCount = (k: SeatInterior) => (k === 'int_chair' ? CHAIR.rows * 5 - 2 : EMU_BENCHES.length * 3);
/** The seat to start in: a window seat that looks forward, on the right, with a whole window ahead. */
export const defaultSeat = (k: SeatInterior) => (k === 'int_chair' ? 20 : 40);
const nearestBay = (x: number, first: number, pitch: number, n: number) => Math.min(n, Math.max(1, Math.round((x - first) / pitch) + 1));
export function seatView(k: SeatInterior, number: number): SeatView {
  const n = Math.min(seatCount(k), Math.max(1, Math.round(number) || 1));
  if (k === 'int_chair') {
    const row = Math.floor((n - 1) / 5), i = (n - 1) % 5, z = i < 3 ? CHAIR.left[i] : CHAIR.right[4 - i], facing = row < CHAIR.rows / 2 ? 1 : -1, cx = CHAIR.x0 + row * CHAIR.pitch, x = cx - facing * 0.13;
    return { number: n, x, y: FLOOR + CHAIR.eyeY, z: z * 0.99, side: z < 0 ? -1 : 1, facing, bay: nearestBay(x + facing * 0.5, CHAIR.firstX, CHAIR.bayPitch, CHAIR.bays), row: row + 1, window: Math.abs(z) > 1.2, look: 33, seat: { x: cx, y: FLOOR + CHAIR.cushionY, z } };
  }
  const b = EMU_BENCHES[Math.floor((n - 1) / 3)], i = (n - 1) % 3, z = b.side * (EMU.half - 0.22 - i * EMU.place), x = b.x + b.facing * 0.2;
  return { number: n, x, y: FLOOR + EMU.eyeY, z, side: b.side, facing: b.facing, bay: nearestBay(x + b.facing * 0.55, EMU.firstX, EMU.step, EMU.bays), row: b.row + 1, window: i === 0, look: 40, seat: { x: b.x + b.facing * 0.24, y: FLOOR + EMU.seatY, z } };
}
/** The window seat nearest to a bay on a side, for "bay:6" and "side:L". Prefers one that looks forward. */
export function seatAtBay(k: SeatInterior, bay: number, side: -1 | 1): number { let best = defaultSeat(k), bs = Infinity; for (let n = 1; n <= seatCount(k); n++) { const v = seatView(k, n); if (!v.window || v.side !== side) continue; const s = Math.abs(v.bay - bay) * 2 + (v.facing > 0 ? 0 : 1); if (s < bs) { bs = s; best = n; } } return best; }
export const isSeatInterior = (id: string | undefined): id is SeatInterior => id === 'int_chair' || id === 'int_emu';
/** Where to stand for the open door view, coach space. A local has four doorways a side; the others have one near each end. */
export const doorView = (k: string | undefined, side: -1 | 1) => (k === 'int_emu' ? { x: EMU.doors[2] - 0.12, y: FLOOR + 1.5, z: side * 1.4, wall: EMU.half } : { x: 10.93, y: FLOOR + 1.5, z: side * 1.12, wall: 1.545 });
