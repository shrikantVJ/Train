/**
 * Farm parcels. One integer-hash algorithm, evaluated here for planting and in the terrain shader for painting, so a cotton row
 * is planted exactly where the ground is painted as cotton.
 *
 *   parcelAt(x, z, biome) -> { id, crop, edge, dir, path, fallow }
 *     x, z   world metres (doubles). biome: LandId, used only until the terrain system has registered the route (setFieldContext).
 *     crop   key of BIOMES[].crops, or 'ploughed' (bare tilled soil) or 'fallow' (natural ground, scrub allowed)
 *     edge   metres to the nearest parcel boundary: the bund or grass strip sits at edge < BUND_HALF
 *     dir    furrow / row direction in radians: rows run along (cos dir, sin dir) in (x, z)
 *     path   metres to the nearest cart track (3 m wide, tree-lined in real life): keep crops out of path < 2.2
 * The caller must also check fieldMaskAt() from ./index (0 on hills, railway land, rivers, stations).
 */
import { hash2 } from '../../core/rng';
import { BIOMES, type LandId } from '../biomes';

export const BUND_HALF = 0.55, PATH_HALF = 1.7, DOMAIN = 760, SLOTS = 32;
export const BIOME_LIST = Object.keys(BIOMES) as LandId[];
export const BIOME_INDEX = Object.fromEntries(BIOME_LIST.map((b, i) => [b, i])) as Record<LandId, number>;
export interface Parcel { id: number; crop: string; edge: number; dir: number; path: number; fallow: boolean; /** 0..1 random per parcel */ rnd: number; slot: number }

/** Look of each crop from a distance: canopy colour, soil cover 0..1, row spacing in metres (0 = broadcast), standing height in metres, late-December growth. */
export interface CropLook { color: string; alt: string; cover: number; row: number; wet: number; height: number }
export const CROP_LOOKS: Record<string, CropLook> = {
  paddy: { color: '#6c7640', alt: '#93874f', cover: 0.93, row: 0.25, wet: 0.35, height: 0.75 }, stubble: { color: '#a08c62', alt: '#947c56', cover: 0.62, row: 0.3, wet: 0, height: 0.2 }, cotton: { color: '#62603f', alt: '#706248', cover: 0.6, row: 0.95, wet: 0, height: 1.05 },
  sugarcane: { color: '#6b7a43', alt: '#83854f', cover: 0.96, row: 1.3, wet: 0.05, height: 2.7 }, jowar: { color: '#667343', alt: '#868052', cover: 0.8, row: 0.55, wet: 0, height: 1.75 }, tur: { color: '#5a663b', alt: '#756d42', cover: 0.78, row: 1.1, wet: 0, height: 1.6 },
  banana: { color: '#54713a', alt: '#667f42', cover: 0.85, row: 1.9, wet: 0.1, height: 3.0 }, wheat: { color: '#627e42', alt: '#73874b', cover: 0.9, row: 0.23, wet: 0.05, height: 0.6 }, mustard: { color: '#a3963f', alt: '#7f8543', cover: 0.9, row: 0.4, wet: 0, height: 1.1 },
  wheat_young: { color: '#5f7f3a', alt: '#6f8a44', cover: 0.52, row: 0.23, wet: 0.08, height: 0.12 }, flooded: { color: '#6d7a4a', alt: '#5e6a48', cover: 0.1, row: 0.25, wet: 0.9, height: 0.1 }, saffron: { color: '#77664a', alt: '#6d6a45', cover: 0.12, row: 0.5, wet: 0, height: 0.1 },
  orchard: { color: '#85784f', alt: '#7a6b48', cover: 0.5, row: 0, wet: 0, height: 0.12 }, poplars: { color: '#6f7a45', alt: '#7a7048', cover: 0.55, row: 0.23, wet: 0.05, height: 0.12 }, cashew: { color: '#8a7a4c', alt: '#8f6a45', cover: 0.4, row: 0, wet: 0, height: 0.1 }, areca_garden: { color: '#5f7038', alt: '#6a6a3e', cover: 0.7, row: 0, wet: 0.2, height: 0.2 }, mango_orchard: { color: '#77734a', alt: '#80704a', cover: 0.45, row: 0, wet: 0, height: 0.1 },
  ploughed: { color: '#8a7355', alt: '#7a6448', cover: 0, row: 0.7, wet: 0, height: 0 }, fallow: { color: '#8f8052', alt: '#8f8052', cover: 0, row: 0, wet: 0, height: 0 },
};
export const CROP_KEYS = Object.keys(CROP_LOOKS);

/** 32 equal slots per biome: crops by weight, about one parcel in nine freshly ploughed, the rest fallow. The shader reads the same list as a texture. */
const slotCache = new Map<LandId, string[]>();
export function cropSlots(b: LandId): string[] {
  let s = slotCache.get(b); if (s) return s; const B = BIOMES[b], n = Math.round(SLOTS * Math.min(1, B.field.share)), ploughed = Math.round(n * 0.11), k = n - ploughed, e = Object.entries(B.crops), sum = e.reduce((a, [, w]) => a + w, 0) || 1; s = [];
  let acc = 0; for (const [c, w] of e) { acc += w; while (s.length < Math.round((acc / sum) * k)) s.push(c); } while (s.length < n) s.push('ploughed'); while (s.length < SLOTS) s.push('fallow'); slotCache.set(b, s); return s;
}

let biomeOf: ((x: number, z: number) => LandId) | null = null; const domains = new Map<string, Domain>();
/** Called by the terrain system so whole farming neighbourhoods take one biome from the route. */
export function setFieldContext(f: ((x: number, z: number) => LandId) | null) { biomeOf = f; domains.clear(); }
export interface Domain { biome: LandId; angByte: number; cos: number; sin: number; w: number; h: number }
export function domainOf(i: number, j: number, fallback: LandId): Domain {
  const key = `${i},${j}`; let d = domains.get(key); if (d) return d; const biome = biomeOf ? biomeOf((i + 0.5) * DOMAIN, (j + 0.5) * DOMAIN) : fallback, angByte = Math.floor(hash2(i + 71, j - 33) * 255), a = (angByte / 255) * Math.PI, size = BIOMES[biome].field.size;
  d = { biome, angByte, cos: Math.cos(a), sin: Math.sin(a), w: size * 1.05, h: size * 0.56 }; if (biomeOf) { if (domains.size > 6000) domains.clear(); domains.set(key, d); } return d;
}
const h1 = (a: number, b: number) => hash2(a, b) - 0.5;
/** Large-scale warp so cart tracks and field rows bend; same sines in GLSL with phases kept small. */
export const WARP = [173, 311, 197, 283] as const;
export function parcelAt(x: number, z: number, biome: LandId, out: Parcel = {} as Parcel): Parcel {
  const wx = x + 16 * Math.sin(z / WARP[0]) + 22 * Math.sin(z / WARP[1]), wz = z + 16 * Math.sin(x / WARP[2]) + 22 * Math.sin(x / WARP[3]);
  // neighbourhood ("domain") on a jittered brick lattice
  let v = wz / DOMAIN, dj = Math.floor(v); const rb = (j: number) => j + h1(j, 911) * 0.5; if (v < rb(dj)) dj--; else if (v >= rb(dj + 1)) dj++;
  const u = wx / DOMAIN; let di = Math.floor(u); const cb = (i: number) => i + h1(i, dj * 7 + 5) * 0.5; if (u < cb(di)) di--; else if (u >= cb(di + 1)) di++;
  const path = Math.min(v - rb(dj), rb(dj + 1) - v, u - cb(di), cb(di + 1) - u) * DOMAIN, D = domainOf(di, dj, biome);
  const lx = wx - (di + 0.5) * DOMAIN, lz = wz - (dj + 0.5) * DOMAIN, px = lx * D.cos + lz * D.sin, pz = -lx * D.sin + lz * D.cos, sx = di * 131, sz = dj * 197;
  v = pz / D.h; let j = Math.floor(v); const r2 = (q: number) => q + h1(q + sx, sz + 17) * 0.52; if (v < r2(j)) j--; else if (v >= r2(j + 1)) j++;
  const lo = r2(j), hi = r2(j + 1), tilt = h1(j + sx + 9, sz - 41) * 0.34, uu = px / D.w + (v - (j + 0.5)) * tilt; let i = Math.floor(uu); const c2 = (q: number) => q + h1(q + sx, sz + j * 57 + 23) * 0.56; if (uu < c2(i)) i--; else if (uu >= c2(i + 1)) i++;
  const a = c2(i), b = c2(i + 1); let du = Math.min(uu - a, b - uu) * D.w; const dv = Math.min(v - lo, hi - v) * D.h; let half = 0; if (hash2(i * 3 + sx, j * 5 + sz) < 0.38) { const m = (a + b) * 0.5; half = uu > m ? 1 : 0; du = Math.min(du, Math.abs(uu - m) * D.w); }
  const t = hash2(i * 2 + half + sx * 3, j + sz * 3), rnd = hash2(i * 2 + half + sx * 5 + 3, j + sz * 7), slot = Math.floor(t * SLOTS), across = rnd < 0.3; const crop = cropSlots(D.biome)[slot];
  // rows run along the local x axis (or z when 'across'), rotated back to world
  out.id = (Math.imul(i * 2 + half + sx, 73856093) ^ Math.imul(j + sz, 19349663)) >>> 0; out.crop = crop; out.edge = Math.min(du, dv, path - PATH_HALF); out.dir = across ? Math.atan2(D.cos, -D.sin) : Math.atan2(D.sin, D.cos); out.path = path; out.fallow = crop === 'fallow'; out.rnd = rnd; out.slot = slot; return out;
}

/** GLSL twin of parcelAt. Needs uniforms uDomI, uDomF, uWarpPh, uDomTex, uFieldTex and defines the struct filled for each fragment. p is scene-space xz. */
export const PARCEL_GLSL = /* glsl */ `
uniform ivec2 uDomI; uniform vec2 uDomF; uniform vec4 uWarpPh; uniform highp sampler2D uDomTex; uniform highp sampler2D uFieldTex;
float kh(int x,int y){ uint h=uint(x)*374761393u+uint(y)*668265263u; h=(h^(h>>13u))*1274126177u; h=h^(h>>16u); return float(h>>8u)/16777216.0; }
struct Par { float edge; float path; float t; float rnd; vec2 q; float across; int biome; vec2 cs; };
float krb(int j,int a){ return (kh(j,911)-0.5)*0.5+float(j-a); }
Par parcel(vec2 p){
  Par o; vec2 w=p+vec2(16.0*sin(p.y/173.0+uWarpPh.x)+22.0*sin(p.y/311.0+uWarpPh.y),16.0*sin(p.x/197.0+uWarpPh.z)+22.0*sin(p.x/283.0+uWarpPh.w));
  vec2 g=w/760.0+uDomF; ivec2 f=ivec2(floor(g)); int dj=f.y+uDomI.y; float lo=krb(dj,uDomI.y),hi=krb(dj+1,uDomI.y); if(g.y<lo){dj--;hi=lo;lo=krb(dj,uDomI.y);} else if(g.y>=hi){dj++;lo=hi;hi=krb(dj+1,uDomI.y);}
  int di=f.x+uDomI.x; int hy=dj*7+5; float a=float(di-uDomI.x)+(kh(di,hy)-0.5)*0.5,b=float(di+1-uDomI.x)+(kh(di+1,hy)-0.5)*0.5; if(g.x<a){di--;b=a;a=float(di-uDomI.x)+(kh(di,hy)-0.5)*0.5;} else if(g.x>=b){di++;a=b;b=float(di+1-uDomI.x)+(kh(di+1,hy)-0.5)*0.5;}
  o.path=min(min(g.y-lo,hi-g.y),min(g.x-a,b-g.x))*760.0; vec4 D=texelFetch(uDomTex,ivec2(di&63,dj&63),0); o.biome=int(D.r*255.0+0.5); float an=D.g*3.14159265359; vec2 cs=vec2(cos(an),sin(an)); o.cs=cs; float size=D.b*255.0;
  vec2 l=(g-vec2(float(di-uDomI.x)+0.5,float(dj-uDomI.y)+0.5))*760.0; vec2 q=vec2(l.x*cs.x+l.y*cs.y,-l.x*cs.y+l.y*cs.x); o.q=q; int sx=di*131, sz=dj*197; float W=size*1.05,H=size*0.56;
  float v=q.y/H; int j=int(floor(v)); lo=float(j)+(kh(j+sx,sz+17)-0.5)*0.52; hi=float(j+1)+(kh(j+1+sx,sz+17)-0.5)*0.52; if(v<lo){j--;hi=lo;lo=float(j)+(kh(j+sx,sz+17)-0.5)*0.52;} else if(v>=hi){j++;lo=hi;hi=float(j+1)+(kh(j+1+sx,sz+17)-0.5)*0.52;}
  float u=q.x/W+(v-(float(j)+0.5))*(kh(j+sx+9,sz-41)-0.5)*0.34; int i=int(floor(u)); int cy=sz+j*57+23; a=float(i)+(kh(i+sx,cy)-0.5)*0.56; b=float(i+1)+(kh(i+1+sx,cy)-0.5)*0.56; if(u<a){i--;b=a;a=float(i)+(kh(i+sx,cy)-0.5)*0.56;} else if(u>=b){i++;a=b;b=float(i+1)+(kh(i+1+sx,cy)-0.5)*0.56;}
  float du=min(u-a,b-u)*W, dv=min(v-lo,hi-v)*H; int hf=0; if(kh(i*3+sx,j*5+sz)<0.38){ float m=(a+b)*0.5; hf=u>m?1:0; du=min(du,abs(u-m)*W); }
  o.t=kh(i*2+hf+sx*3,j+sz*3); o.rnd=kh(i*2+hf+sx*5+3,j+sz*7); o.across=o.rnd<0.3?1.0:0.0; o.edge=min(min(du,dv),o.path-1.7); return o;
}`;
