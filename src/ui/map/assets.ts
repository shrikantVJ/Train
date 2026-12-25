/** The map's own files, built by dev/map.build.py. Imported as URLs so the single-file build can embed them. */
import * as THREE from 'three';
import mapUrl from './assets/map.bin?url'; import landUrl from './assets/land.webp?url'; import indiaUrl from './assets/india.webp?url'; import shelfUrl from './assets/shelf.webp?url';
import reliefUrl from './assets/relief.webp?url'; import coverUrl from './assets/cover.webp?url'; import lightsUrl from './assets/lights.webp?url'; import heightUrl from './assets/height.webp?url';
import { WIN, mx, my } from './geo';

interface Raw { coast: number[][]; border: number[][]; india: number[][]; states: number[][]; rivers: number[][]; cities: [string, number, number, number, number, number][] }
export interface City { name: string; x: number; y: number; pop: number; home: boolean; rank: number }
export interface MapFiles { lines: Record<'coast' | 'border' | 'india' | 'states' | 'rivers', Float32Array[]>; cities: City[] }

export async function loadMapFiles(): Promise<MapFiles> {
  const buf = await (await fetch(mapUrl)).arrayBuffer(), h = new Uint8Array(buf, 0, 2);
  const raw = (h[0] === 0x1f && h[1] === 0x8b ? await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).json() : JSON.parse(new TextDecoder().decode(buf))) as Raw;
  const dec = (l: number[]) => { const o = new Float32Array(l.length); let x = 0, y = 0; for (let i = 0; i < l.length; i += 2) { x += l[i]; y += l[i + 1]; o[i] = mx(x / 1e4); o[i + 1] = my(y / 1e4); } return o; };
  return { lines: { coast: raw.coast.map(dec), border: raw.border.map(dec), india: raw.india.map(dec), states: raw.states.map(dec), rivers: raw.rivers.map(dec) }, cities: raw.cities.map(([name, lon, lat, pop, home, rank]) => ({ name, x: mx(lon), y: my(lat), pop, home: !!home, rank })) };
}

export interface MapTextures { land: THREE.Texture; india: THREE.Texture; shelf: THREE.Texture; relief: THREE.Texture; cover: THREE.Texture; lights: THREE.Texture; height: THREE.Texture; /** ground height 0..1 for labels and picking */ heightAt(x: number, y: number): number }
async function tex(url: string, gray: boolean, aniso: number): Promise<{ t: THREE.Texture; bmp: ImageBitmap }> {
  const bmp = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); const t = new THREE.Texture(bmp);
  t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = aniso; if (gray) t.format = THREE.RedFormat; t.unpackAlignment = 1; t.needsUpdate = true; return { t, bmp };
}
export async function loadTextures(aniso: number): Promise<MapTextures> {
  const [land, india, shelf, relief, cover, lights, height] = await Promise.all([tex(landUrl, true, aniso), tex(indiaUrl, true, 1), tex(shelfUrl, true, 1), tex(reliefUrl, true, aniso), tex(coverUrl, false, 1), tex(lightsUrl, true, aniso), tex(heightUrl, true, 1)]);
  height.t.minFilter = THREE.LinearFilter; height.t.generateMipmaps = false;
  const w = height.bmp.width, h = height.bmp.height, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true })!; g.drawImage(height.bmp, 0, 0); const px = g.getImageData(0, 0, w, h).data, at = (i: number, j: number) => px[(Math.min(h - 1, Math.max(0, j)) * w + Math.min(w - 1, Math.max(0, i))) * 4] / 255;
  const heightAt = (x: number, y: number) => { const u = ((x - WIN.x0) / (WIN.x1 - WIN.x0)) * w - 0.5, v = ((WIN.y1 - y) / (WIN.y1 - WIN.y0)) * h - 0.5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b; };
  return { land: land.t, india: india.t, shelf: shelf.t, relief: relief.t, cover: cover.t, lights: lights.t, height: height.t, heightAt };
}
