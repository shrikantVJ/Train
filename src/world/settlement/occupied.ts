/** Ground taken by buildings, yards and roads. The scatter system asks before it plants. Filled by the planner, which runs ahead of it. */
interface Rect { x: number; z: number; c: number; s: number; x0: number; z0: number; x1: number; z1: number }
const G = 24, grid = new Map<string, Rect[]>(), key = (i: number, j: number) => `${i},${j}`;
/** Rectangle in part axes (x0..x1 along its front direction) turned by yaw. Returns a remover. */
export function occupy(x: number, z: number, yaw: number, x0: number, z0: number, x1: number, z1: number): () => void {
  const r: Rect = { x, z, c: Math.cos(yaw), s: Math.sin(yaw), x0, z0, x1, z1 }, rad = Math.hypot(Math.max(-x0, x1), Math.max(-z0, z1)), cells: string[] = [];
  for (let i = Math.floor((x - rad - 2) / G); i <= (x + rad + 2) / G; i++) for (let j = Math.floor((z - rad - 2) / G); j <= (z + rad + 2) / G; j++) { const k = key(i, j); let l = grid.get(k); if (!l) grid.set(k, (l = [])); l.push(r); cells.push(k); }
  return () => { for (const k of cells) { const l = grid.get(k); if (!l) continue; const i = l.indexOf(r); if (i >= 0) l.splice(i, 1); if (!l.length) grid.delete(k); } };
}
export function occupiedAt(x: number, z: number, margin: number): boolean {
  const l = grid.get(key(Math.floor(x / G), Math.floor(z / G))); if (!l) return false; for (const r of l) { const a = x - r.x, b = z - r.z, u = a * r.c - b * r.s, v = a * r.s + b * r.c; if (u > r.x0 - margin && u < r.x1 + margin && v > r.z0 - margin && v < r.z1 + margin) return true; } return false;
}
/** Would a new rectangle's corners, edges or centre touch something already there? */
export function clashes(x: number, z: number, yaw: number, x0: number, z0: number, x1: number, z1: number, margin = 0.4): boolean {
  const c = Math.cos(yaw), s = Math.sin(yaw), nx = Math.max(2, Math.ceil((x1 - x0) / 6)), nz = Math.max(2, Math.ceil((z1 - z0) / 6)); for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) { const u = x0 + ((x1 - x0) * i) / nx, v = z0 + ((z1 - z0) * j) / nz; if (occupiedAt(x + u * c + v * s, z - u * s + v * c, margin)) return true; } return false;
}
export const clearOccupied = () => grid.clear();
