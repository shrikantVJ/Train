/** Terrain surface: farm parcels, soils, rock and railway bank in one MeshStandardMaterial, so lights, shadows, fog and env all apply. */
import * as THREE from 'three';
import type { Ctx, BiomeId, Tier } from '../../core/contracts';
import { hash2 } from '../../core/rng';
import { BIOMES } from '../biomes';
import { BIOME_INDEX, BIOME_LIST, CROP_LOOKS, DOMAIN, PARCEL_GLSL, SLOTS, WARP, cropSlots, domainOf } from './fields';
import { GROUND_LAYERS } from './heightField';

const LAYERS = [...GROUND_LAYERS, 'rock_granite', 'rock_basalt', 'rock_sandstone'] as const;
const FALLBACK: Record<string, string> = { soil_red: '#9a6442', soil_black: '#4c4138', grass_dry: '#a08a55', grass_green: '#66753a', paddy_mud: '#6a5a44', gravel: '#8b8074', sand: '#c2ab84', asphalt: '#5a5855', rock_granite: '#94867a', rock_basalt: '#5d5650', rock_sandstone: '#a9785a' };
const ALIAS: Record<string, string> = { sand: 'soil_red', asphalt: 'concrete', gravel: 'ballast', paddy_mud: 'soil_black', grass_green: 'grass_dry' };
/** Texture scales: metres per repeat and rotation. 0 detail, 1 broad, 2 far, 3-5 noise. */
const SCALES: [number, number][] = [[4, 0], [13.7, 0.62], [61, 1.31], [9.3, 0.4], [47, 1.1], [430, 0.75], [2300, 0.2]];

/** Four tiling fbm channels, 256 px. */
function noiseTexture(): THREE.DataTexture {
  const N = 256, d = new Uint8Array(N * N * 4), sm = (t: number) => t * t * (3 - 2 * t); for (let c = 0; c < 4; c++) { const f = new Float32Array(N * N); let amp = 1; for (let o = 0; o < 6; o++) { const P = 4 << o, S = N / P; if (S < 1) break; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / S, v = y / S, i = Math.floor(u), j = Math.floor(v), a = sm(u - i), b = sm(v - j), h = (p: number, q: number) => hash2((p % P) + c * 977 + o * 131, (q % P) + c * 53 + 7); f[y * N + x] += amp * ((h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b); } amp *= 0.55; } let lo = 1e9, hi = -1e9; for (const v of f) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < f.length; i++) d[i * 4 + c] = ((f[i] - lo) / (hi - lo)) * 255; }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
const srgb = (h: string) => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };

export interface TerrainMaterials { tile: THREE.MeshStandardMaterial[]; ribbon: THREE.MeshStandardMaterial; focus(ctx: Ctx, x: number, z: number): void; /** recompile for a new quality tier */ retune(t: Tier): void; dispose(): void }
export async function createTerrainMaterials(ctx: Ctx, ranges: number[], biomeAt: (x: number, z: number) => BiomeId): Promise<TerrainMaterials> {
  let tier = ctx.quality.tier; const S = Math.min(ctx.quality.textureMax, tier === 'low' ? 256 : tier === 'medium' ? 512 : 1024), n = LAYERS.length, A = new Uint8Array(S * S * 4 * n), B = new Uint8Array(S * S * 4 * n), mean = LAYERS.map(() => new THREE.Vector3()); const cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d', { willReadFrequently: true })!;
  const pixels = async (id: string) => { const t = await ctx.assets.texture(id); g.globalCompositeOperation = 'copy'; g.drawImage(t.image as CanvasImageSource, 0, 0, S, S); return g.getImageData(0, 0, S, S).data; };
  const lin = (v: number) => Math.pow(v / 255, 2.2), noise = noiseTexture(), nd = noise.image.data as Uint8Array;
  for (let l = 0; l < n; l++) {
    const o = l * S * S * 4, id = LAYERS[l], fb = srgb(FALLBACK[id]); let ok = false; const m = [0, 0, 0];
    for (const src of [id, ALIAS[id]]) if (src && !ok) try { const [a, nn, r] = [await pixels(`${src}_a`), await pixels(`${src}_n`), await pixels(`${src}_orm`)]; A.set(a, o); for (let i = 0; i < S * S; i++) { B[o + i * 4] = nn[i * 4]; B[o + i * 4 + 1] = nn[i * 4 + 1]; B[o + i * 4 + 2] = r[i * 4 + 1]; B[o + i * 4 + 3] = r[i * 4]; } ok = true; } catch { /* not made yet */ }
    if (!ok) for (let i = 0; i < S * S; i++) { const v = nd[((i % 256) + (((i / S) | 0) % 256) * 256) * 4 + (l % 4)] / 255, k = 0.75 + 0.5 * v; A[o + i * 4] = fb[0] * k; A[o + i * 4 + 1] = fb[1] * k; A[o + i * 4 + 2] = fb[2] * k; A[o + i * 4 + 3] = 255; B[o + i * 4] = B[o + i * 4 + 1] = 128; B[o + i * 4 + 2] = 225; B[o + i * 4 + 3] = 255; }
    for (let i = 0; i < S * S; i += 7) for (let c = 0; c < 3; c++) m[c] += lin(A[o + i * 4 + c]); const q = Math.ceil((S * S) / 7); mean[l].set(m[0] / q, m[1] / q, m[2] / q); await new Promise((r) => setTimeout(r));
  }
  const arr = (d: Uint8Array, color: boolean) => { const t = new THREE.DataArrayTexture(d, S, S, n); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(ctx.quality.anisotropy, ctx.renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t; };
  const alb = arr(A, true), nrm = arr(B, false);
  // crops: row 0 colour + cover, row 1 second colour + row spacing, row 2 wetness, per biome; last texels hold soil layer, rock layer, bund strength
  const nb = BIOME_LIST.length, W = SLOTS + 1, F = new Uint8Array(W * nb * 3 * 4); BIOME_LIST.forEach((b, bi) => { const slots = cropSlots(b), gr = BIOMES[b].ground, soil = (['soil_red', 'soil_black', 'paddy_mud', 'grass_dry'] as const).reduce((p, k) => ((gr[k] ?? 0) * (k === 'grass_dry' ? 0.3 : 1) > (gr[p] ?? 0) * (p === 'grass_dry' ? 0.3 : 1) ? k : p), 'soil_red' as string), rk = BIOMES[b].hills.rock;
    slots.forEach((c, s) => { const L = CROP_LOOKS[c] ?? CROP_LOOKS.stubble; F.set([...srgb(L.color), L.cover * 255], (bi * 3 * W + s) * 4); F.set([...srgb(L.alt), (L.row / 3) * 255], ((bi * 3 + 1) * W + s) * 4); F.set([L.wet * 255, c === 'ploughed' ? 255 : 0, c === 'fallow' ? 255 : 0, 255], ((bi * 3 + 2) * W + s) * 4); });
    F.set([(LAYERS as readonly string[]).indexOf(soil), 8 + (rk === 'granite' ? 0 : rk === 'sandstone' || rk === 'laterite' ? 2 : 1), BIOMES[b].field.bunds ? 255 : 90, 255], (bi * 3 * W + SLOTS) * 4); });
  const field = new THREE.DataTexture(F, W, nb * 3); field.needsUpdate = true; const DT = new Uint8Array(64 * 64 * 4), dom = new THREE.DataTexture(DT, 64, 64); dom.needsUpdate = true; const owner = new Int32Array(64 * 64 * 2).fill(1 << 30);
  const u = { uAlb: { value: alb }, uNrm: { value: nrm }, uNoise: { value: noise }, uFieldTex: { value: field }, uDomTex: { value: dom }, uDomI: { value: new THREE.Vector2() }, uDomF: { value: new THREE.Vector2() }, uWarpPh: { value: new THREE.Vector4() }, uOff: { value: SCALES.map(() => new THREE.Vector2()) }, uMean: { value: mean }, uOrgY: { value: 0 }, uOrgM: { value: new THREE.Vector2() }, uFocus: { value: new THREE.Vector2() }, uWet: ctx.uniforms.uWet };
  const rot = SCALES.map(([s, r]) => `mat2(${(Math.cos(r) / s).toFixed(8)},${(Math.sin(r) / s).toFixed(8)},${(-Math.sin(r) / s).toFixed(8)},${(Math.cos(r) / s).toFixed(8)})`);
  const uv = (k: number, p = 'p') => `(${rot[k]}*${p}+uOff[${k}])`, back = (k: number, v: string) => `(mat2(${Math.cos(SCALES[k][1]).toFixed(6)},${(-Math.sin(SCALES[k][1])).toFixed(6)},${Math.sin(SCALES[k][1]).toFixed(6)},${Math.cos(SCALES[k][1]).toFixed(6)})*${v})`;
  const make = (range: number) => {
    const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, dithering: true }), morph = { value: new THREE.Vector2(range * 0.84, range * 0.98) }; m.name = 'terrain'; m.userData.morph = morph; m.customProgramCacheKey = () => `terrain-${tier}`;
    m.onBeforeCompile = (s) => { const hi = tier === 'high' || tier === 'ultra', low = tier === 'low';
      Object.assign(s.uniforms, u, { uMorph: morph });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute float aM; attribute vec4 aN2; attribute vec4 aSA; attribute vec4 aG0; attribute vec4 aG1; attribute vec4 aTint; attribute vec4 aNn; uniform vec2 uFocus; uniform vec2 uMorph;
varying vec3 vP; varying vec4 vSA; varying vec4 vG0; varying vec4 vG1; varying vec4 vTn; varying vec3 vGN; varying vec2 vFA; float tMorph;`)
        .replace('#include <beginnormal_vertex>', `{ vec3 w0=(modelMatrix*vec4(position,1.0)).xyz; tMorph=smoothstep(uMorph.x,uMorph.y,distance(w0.xz,uFocus)); } vec3 objectNormal=normalize(mix(aNn.xyz,aN2.xyz,tMorph));`)
        .replace('#include <begin_vertex>', `vec3 transformed=vec3(position.x,mix(position.y,aM,tMorph),position.z); vP=(modelMatrix*vec4(transformed,1.0)).xyz; vSA=aSA; vG0=aG0; vG1=aG1; vTn=aTint; vGN=objectNormal; vFA=vec2(aN2.w,aNn.w);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray; uniform sampler2DArray uAlb; uniform sampler2DArray uNrm; uniform sampler2D uNoise; uniform vec2 uOff[${SCALES.length}]; uniform vec3 uMean[${n}]; uniform float uOrgY; uniform vec2 uOrgM; uniform float uWet;
varying vec3 vP; varying vec4 vSA; varying vec4 vG0; varying vec4 vG1; varying vec4 vTn; varying vec3 vGN; varying vec2 vFA; float gAO; float gRough; vec3 gN;
${PARCEL_GLSL}
struct Lay { vec3 c; vec2 n; float r; float o; };
/* one ground set, sampled at two rotated scales so repeats never line up; farther away the larger scales take over */
Lay lay(int L, vec2 p, float k, float nz){ float l=float(L); float t=clamp(k+(nz-0.5)*1.5+0.28,0.0,1.0); Lay o;
  vec4 a=texture(uAlb,vec3(${uv(0)},l)), b=texture(uNrm,vec3(${uv(0)},l)); vec4 a1=texture(uAlb,vec3(${uv(1)},l)); ${low ? 'vec4 b1=b;' : `vec4 b1=texture(uNrm,vec3(${uv(1)},l));`}
  ${hi ? `if(k>0.6){ vec4 a2=texture(uAlb,vec3(${uv(2)},l)); a1=mix(a1,a2,0.5*smoothstep(0.6,1.0,k)); }` : ''}
  vec3 mean=uMean[L]; o.c=mix(a.rgb,a1.rgb,t); o.c=max(mean+(o.c-mean)*(1.0+0.5*t*(1.0-t)*2.0),vec3(0.002)); vec2 n0=b.xy*2.0-1.0, n1=b1.xy*2.0-1.0; ${low ? '' : `n1=${back(1, 'n1')};`} o.n=mix(n0,n1,t); o.r=mix(b.z,b1.z,t); o.o=mix(b.w,b1.w,t); return o; }
/* one loose thing per cell (stone, clod, tuft): x cover, y contact shade, zw offset from its middle. N cells repeat every 903 m with the origin */
vec4 bit(vec2 w,float cell,int N,float dens,float size){ vec2 g=w/cell, c=floor(g), f=g-c; int ix=int(mod(c.x,float(N))), iy=int(mod(c.y,float(N))); float a=kh(ix,iy), b=kh(ix+517,iy-91), e=fract(a*57.31), t=e*3.14; if(a>dens) return vec4(0.0);
  float rr=size*(0.35+0.65*b*b); vec2 d=f-(vec2(rr+0.06)+(1.0-2.0*rr-0.12)*vec2(fract(b*31.7),fract(a*113.3))); d=vec2(d.x*cos(t)+d.y*sin(t),(-d.x*sin(t)+d.y*cos(t))*(1.15+0.7*e))/rr; float l=length(d)*(1.0+0.16*cos(atan(d.y,d.x)*3.0+e*40.0)); return vec4(1.0-smoothstep(0.72,1.0,l),1.0-smoothstep(0.7,1.75,l),d*(0.7+0.6*b)); }
vec3 toward(vec3 c, vec3 mean, vec3 goal, float k){ return mix(c, c/max(mean,vec3(0.01))*goal, k); }
`)
        .replace('#include <map_fragment>', `
  vec2 p=vP.xz; float vd=length(vViewPosition); float k=smoothstep(14.0,90.0,vd); vec3 gn=normalize(vGN); float slope=1.0-gn.y;
  vec4 nA=texture2D(uNoise,${uv(3)}), nB=texture2D(uNoise,${uv(4)}), nC=texture2D(uNoise,${uv(5)}), nD=texture2D(uNoise,${uv(6)});
  float field=vSA.x, rock=vSA.y, sand=vSA.z, wet=vSA.w, form=vFA.x*1.0; vec3 tint=vTn.rgb; float veg=vTn.a;
  // ---- parcels
  Par pr=parcel(p); ivec2 ft=ivec2(int(pr.t*32.0),pr.biome*3); vec4 cr=texelFetch(uFieldTex,ft,0), ca=texelFetch(uFieldTex,ft+ivec2(0,1),0); cr.rgb=pow(cr.rgb,vec3(2.2)); ca.rgb=pow(ca.rgb,vec3(2.2)); vec4 cw=texelFetch(uFieldTex,ft+ivec2(0,2),0), bi=texelFetch(uFieldTex,ivec2(32,pr.biome*3),0)*255.0;
  float fm=smoothstep(0.45,0.55,field+(nA.r-0.5)*0.35), farm=fm*(1.0-cw.z);
  // ---- natural ground: weights broken up by noise, at most the strong ones are sampled
  float wt[8]; wt[0]=vG0.x*(0.4+1.2*nB.r); wt[1]=vG0.y*(0.4+1.2*nB.g); wt[2]=vG0.z*(0.3+1.4*nB.b)*(1.0-0.6*form); wt[3]=vG0.w*(0.3+1.4*nB.a); wt[4]=vG1.x*(0.5+nB.g); wt[5]=vG1.y*(0.3+1.4*nA.b)+form*1.3; wt[6]=vG1.z+sand*3.0*(0.75+0.5*nA.a); wt[7]=vG1.w*smoothstep(0.35,0.6,nB.r)*1.2;
  wt[2]+=(1.0-form)*smoothstep(0.1,0.5,slope)*0.5*nB.a; float mx=1e-3; for(int i=0;i<8;i++) mx=max(mx,wt[i]); Lay G; G.c=vec3(0.0); G.n=vec2(0.0); G.r=0.0; G.o=0.0; vec3 gm=vec3(0.0); float sw=1e-4;
  for(int i=0;i<8;i++){ float w=smoothstep(${low ? '0.62' : '0.42'},1.0,wt[i]/mx); if(w>0.01){ Lay q=lay(i,p,k,nA[i&3]); G.c+=q.c*w; G.n+=q.n*w; G.r+=q.r*w; G.o+=q.o*w; gm+=uMean[i]*w; sw+=w; } } G.c/=sw; G.n/=sw; G.r/=sw; G.o/=sw; gm/=sw;
  G.c=toward(G.c,gm,tint,0.30*(1.0-sand)*(1.0-form*0.6)); vec3 mac=vec3(0.80+0.40*nC.r)*mix(vec3(1.05,0.98,0.90),vec3(0.95,1.02,0.98),nD.g); G.c*=mac;
  // scrub and dry grass clumps: dark speckle that reads as bushes and canopy from far away
  { float cl=smoothstep(0.50,0.68,nA.g*0.62+nB.b*0.38+(veg-0.5)*0.34), far=smoothstep(60.0,240.0,vd); vec3 bush=mix(vec3(0.060,0.072,0.026),vec3(0.115,0.108,0.042),nA.a)*(0.7+0.6*nC.g); float m=cl*(1.0-farm)*(1.0-form)*(1.0-sand)*(1.0-wet)*mix(0.35,0.86,far)*smoothstep(0.05,0.3,veg); G.c=mix(G.c,bush,m); G.r=mix(G.r,0.95,m); }
  G.c*=mix(vec3(0.80,0.77,0.76),vec3(1.17,1.13,1.05),smoothstep(0.32,0.68,nB.g*0.5+nC.g*0.5)); float relief=0.0, near1=1.0-smoothstep(16.0,46.0,vd), near2=1.0-smoothstep(45.0,130.0,vd), wild=(1.0-form)*(1.0-sand*0.8)*(1.0-wet); vec2 wp=p+uOrgM;
  // rain-cut rills on bare slopes and trodden, paler ground
  { float bare=smoothstep(0.52,0.66,nB.r*0.6+nA.b*0.4)*wild*(1.0-veg*0.5); G.c=mix(G.c,G.c*vec3(1.22,1.15,1.06),bare*0.6); G.r=mix(G.r,1.0,bare*0.4); }
${low ? '' : `if(near2>0.0){ vec4 t1=bit(wp,2.1,430,(0.42+0.35*veg)*smoothstep(0.30,0.62,nB.a*0.6+nA.g*0.4),0.30); float bl=0.72+0.5*nA.a; vec3 tc=mix(vec3(0.30,0.235,0.115),vec3(0.135,0.150,0.050),smoothstep(0.35,0.7,nC.b+vG0.w*0.35))*bl*(0.62+0.55*clamp(length(t1.zw),0.0,1.0)); float f1=near2*wild*(1.0-farm); G.c*=1.0-0.42*t1.y*f1; G.c=mix(G.c,tc,t1.x*f1*0.85); relief+=t1.x*0.10*f1; }
  if(near1>0.0){ vec4 t2=bit(wp,0.86,1050,(0.10+0.55*vG1.y+0.5*rock)*(0.4+1.2*nB.r),0.26); float f2=near1*wild*(1.0-farm*0.75); vec3 sc=mix(uMean[int(bi.y)],vec3(0.27,0.235,0.20),0.5)*(0.75+0.6*nA.r); G.c*=1.0-0.45*t2.y*f2; G.c=mix(G.c,sc,t2.x*f2); G.n=mix(G.n,t2.zw*0.8,t2.x*f2); G.r=mix(G.r,0.8,t2.x*f2); }`}
  // footpaths: smooth winding lines people have worn across fields and scrub
  float foot=0.0; { vec2 a=p.yy/vec2(173.0,311.0)+uWarpPh.xy, b=p.xx/vec2(197.0,283.0)+uWarpPh.zw; float S=sin(a.x)+0.8*sin(a.y)+sin(b.x)+0.8*sin(b.y)+(nB.r-0.5)*0.030; vec2 gs=vec2(cos(b.x)/197.0+0.8*cos(b.y)/283.0,cos(a.x)/173.0+0.8*cos(a.y)/311.0); float gl=length(gs), c=S/1.15; float dd=abs(fract(c)-0.5)*1.15/max(gl,1e-4), pxw=max(fwidth(dd),0.01); pxw=min(pxw,3.0); foot=(1.0-smoothstep(0.24,0.42+pxw,dd+(nA.g-0.5)*0.26))*smoothstep(0.0022,0.0045,gl)*min(1.0,0.75/pxw)*(1.0-form)*(1.0-wet); G.c*=1.0-0.22*(1.0-smoothstep(0.4,1.3,dd))*foot; }
  G.c=mix(G.c,mix(gm,tint,0.35)*vec3(1.30,1.24,1.16)*(0.85+0.3*nA.r),foot*0.75);
  vec3 col=G.c; vec2 dn=G.n; float rg=G.r, ao=G.o; float wetT=wet;
  // ---- cultivated land
  if(fm>0.01){ int sl=int(bi.x+0.5); Lay q=lay(sl,p,k,nA.b); vec3 sm=uMean[sl]; vec3 soil=toward(q.c,sm,mix(sm,tint,0.5),0.55)*(0.70+0.46*nC.b)*mix(1.0,0.78,cw.y); soil*=mix(vec3(0.78,0.75,0.74),vec3(1.16,1.12,1.05),smoothstep(0.34,0.66,nB.g*0.5+nB.a*0.2+nC.g*0.3)); float ed=pr.edge, aa=max(fwidth(ed),0.02);
    vec2 rd=pr.across>0.5?vec2(pr.q.x,1.0):vec2(pr.q.y,0.0); float sp=max(ca.w*3.0,0.2), wob=(nB.r-0.5)*1.2, ph=(rd.x+wob*0.35)/sp, fw=fwidth(rd.x)/sp, rf=ca.w>0.01?1.0-smoothstep(0.12,0.38,fw):0.0, rw=0.5+0.5*cos(6.2831853*ph); float hl2=smoothstep(0.8,4.2,ed+(nB.b-0.5)*3.0); rf*=0.25+0.75*hl2;
    float strip=0.5+0.5*cos(6.2831853*rd.x/7.4+pr.rnd*6.0), sf=1.0-smoothstep(0.2,0.5,fwidth(rd.x)/7.4); float grow=clamp(0.62+0.75*(nB.g-0.5)+0.55*(nC.a-0.5)+0.25*(pr.rnd-0.5),0.0,1.2);
    float cov=cr.w*mix(1.0,smoothstep(0.12,0.62,rw+0.35*(nA.a-0.5)+(cr.w-0.62)*1.1),rf)*smoothstep(0.05,0.45,grow+cr.w*0.35-0.2); cov*=mix(0.50,1.0,hl2)*(1.0-0.75*smoothstep(0.63,0.76,nB.a*0.5+nA.g*0.3+nC.r*0.2)); float tw=abs(fract((rd.x+wob*0.3)/9.4+pr.rnd)-0.5)*9.4, trk=(1.0-smoothstep(0.14,0.30,abs(tw-0.78)))*(1.0-smoothstep(0.12,0.45,fwidth(rd.x)))*step(cw.x,0.2); cov*=1.0-0.7*trk; soil*=1.0-0.24*trk; vec3 can=mix(cr.rgb,ca.rgb,clamp(pr.rnd*0.9+(nB.b-0.5)*0.9,0.0,1.0)); Lay cq=lay(cr.w>0.7?3:2,p,k,nA.g); float cl=dot(cq.c,vec3(0.33))/dot(uMean[cr.w>0.7?3:2],vec3(0.33)); can*=mix(vec3(1.0),vec3(1.32,1.12,0.72),0.55*smoothstep(0.48,0.72,nC.r*0.6+nB.g*0.4)); can*=mix(1.0,cl,0.8)*(0.66+0.6*grow)*(0.92+0.16*strip*sf); can*=mix(1.0,0.62+0.5*rw,rf*0.7);
    vec3 fc=mix(soil*mix(1.0,0.72+0.45*rw,rf*(0.4+0.6*cw.y)),can,clamp(cov,0.0,0.97)); vec2 fn=mix(q.n,cq.n*0.8,cov); float tilt=-sin(6.2831853*ph)*rf*mix(0.30,0.12,cr.w)*(1.0-smoothstep(25.0,110.0,vd)*0.5); vec2 ax=pr.across>0.5?pr.cs:vec2(-pr.cs.y,pr.cs.x); fn-=ax*tilt;
${low ? '' : `    if(near1>0.0){ vec4 cd=bit(wp*1.0,0.42,2150,(0.55*cw.y+0.18)*(1.0-cov),0.30); float f3=near1*(1.0-smoothstep(14.0,26.0,vd)); fc*=1.0-0.35*cd.y*f3; fc=mix(fc,soil*(0.9+0.5*nA.r),cd.x*f3); fn=mix(fn,cd.zw*0.7,cd.x*f3); }`}
    fc=mix(fc,sm*mix(vec3(1.0),tint/max(sm,vec3(0.02)),0.35)*vec3(1.25,1.2,1.12)*(0.8+0.35*nA.r),foot*0.8); cov*=1.0-foot;
    float fr=mix(q.r,0.88,cov), fo=mix(q.o,cq.o,cov); float fwt=cw.x*(1.0-cov*0.75)*smoothstep(0.35,0.6,nB.a+0.1);
    // bund: a low earthen wall with grass; widened by the pixel footprint so it never crawls
    float bh=0.30+0.24*(bi.z/255.0), bn=1.0-smoothstep(bh-aa,bh+0.18+aa,ed+(nA.r-0.5)*0.42); bn*=mix(1.0,clamp(1.4/(1.0+aa*1.2),0.0,1.0),step(0.4,aa)); vec3 bc=mix(soil*1.12,mix(vec3(0.17,0.155,0.06),vec3(0.10,0.13,0.035),smoothstep(0.3,0.7,nC.g+cw.x*0.5))*(0.6+0.8*nA.g),0.35+0.5*nA.b); fc=mix(fc,bc*mix(0.75,1.1,smoothstep(0.0,0.5,abs(ed))),bn); fwt*=1.0-bn; float sh=smoothstep(bh+0.1,bh+0.5,ed)*0.0+ (1.0-smoothstep(bh,bh+0.7,ed))*(1.0-bn); fc*=1.0-0.34*sh*(1.0-smoothstep(0.3,1.0,aa)); relief+=(bn*0.26+0.05*rw*rf)*fm*(1.0-smoothstep(0.15,0.5,aa)); { float hd=(1.0-smoothstep(1.2,3.4+min(aa,4.0)*0.6,ed+(nA.r-0.5)*2.4))*smoothstep(0.46,0.60,nB.b*0.7+nC.a*0.3)*smoothstep(110.0,320.0,vd)*step(pr.rnd,0.7); fc=mix(fc,vec3(0.052,0.066,0.026)*(0.7+0.7*nA.g),hd*0.8); }
    // cart track between neighbourhoods
    float pw=1.0-smoothstep(1.5,2.1+aa,pr.path+(nA.a-0.5)*0.5), rut=smoothstep(0.35,0.75,abs(pr.path-0.05))*1.0; vec3 pc=mix(G.c*0.85,sm*vec3(1.35,1.28,1.2)*(0.8+0.4*nA.r),rut*(0.55+0.4*nB.a)); fc=mix(fc,pc,pw*0.9); relief-=pw*rut*0.07; { float pl=smoothstep(0.60,0.66,nB.g*0.55+nA.b*0.45)*pw*rut*smoothstep(0.25,0.5,vG0.w+vG1.x+vSA.w); fwt=max(fwt,pl*1.3); }
    float f2=farm; if(cw.z>0.5){ float e2=max(bn*0.7,pw*0.9)*fm; f2=e2; }
    col=mix(col,fc,f2); dn=mix(dn,fn,f2); rg=mix(rg,fr,f2); ao=mix(ao,fo,f2); wetT=max(wetT,fwt*f2); }
  // ---- rock, triplanar
  vec3 rn=vec3(0.0); float rk=smoothstep(0.34,0.72,rock*0.75+slope*1.5*smoothstep(0.02,0.3,rock+0.1)+(nA.b*0.5+nB.r*0.5-0.5)*0.75-veg*0.10)*(1.0-form);
  if(rk>0.01){ float rl=bi.y; vec3 W=pow(abs(gn),vec3(4.0)); W/=W.x+W.y+W.z; float Yy=vP.y+uOrgY; vec2 pw2=p+uOrgM, px=vec2(pw2.y,Yy), pz=vec2(pw2.x,Yy); vec3 rc=vec3(0.0); float rr=0.0, ro=0.0; const float R1=1.0/7.0, R2=1.0/43.0; float fk=smoothstep(40.0,260.0,vd);
    if(W.y>0.02){ vec4 a=mix(texture(uAlb,vec3(pw2*R1,rl)),texture(uAlb,vec3(pw2*R2,rl)),0.35+0.65*fk), b=mix(texture(uNrm,vec3(pw2*R1,rl)),texture(uNrm,vec3(pw2*R2,rl)),0.35+0.65*fk); rc+=a.rgb*W.y; rn+=vec3(b.x*2.0-1.0,0.0,b.y*2.0-1.0)*W.y; rr+=b.z*W.y; ro+=b.w*W.y; }
    if(W.x>0.02){ vec2 s1=px*R1, s2=px*R2; vec4 a=mix(texture(uAlb,vec3(s1,rl)),texture(uAlb,vec3(s2,rl)),0.35+0.65*fk), b=mix(texture(uNrm,vec3(s1,rl)),texture(uNrm,vec3(s2,rl)),0.35+0.65*fk); rc+=a.rgb*W.x; rn+=vec3(0.0,b.y*2.0-1.0,b.x*2.0-1.0)*W.x; rr+=b.z*W.x; ro+=b.w*W.x; }
    if(W.z>0.02){ vec2 s1=pz*R1, s2=pz*R2; vec4 a=mix(texture(uAlb,vec3(s1,rl)),texture(uAlb,vec3(s2,rl)),0.35+0.65*fk), b=mix(texture(uNrm,vec3(s1,rl)),texture(uNrm,vec3(s2,rl)),0.35+0.65*fk); rc+=a.rgb*W.z; rn+=vec3(b.x*2.0-1.0,b.y*2.0-1.0,0.0)*W.z; rr+=b.z*W.z; ro+=b.w*W.z; }
    if(rl>8.5){ float yb=Yy+(nC.r-0.5)*26.0+(nB.g-0.5)*3.0; float band=texture2D(uNoise,vec2(0.37,yb/70.0)).r*0.6+texture2D(uNoise,vec2(0.11,yb/19.0)).g*0.4; rc*=0.66+0.68*smoothstep(0.3,0.7,band); }
    float streak=texture2D(uNoise,vec2((abs(gn.x)>abs(gn.z)?pw2.y:pw2.x)/21.0,Yy/160.0)).b; rc*=mix(1.0,0.62+0.7*streak,smoothstep(0.25,0.6,slope)); rc*=0.86+0.3*nC.g;
    col=mix(col,rc,rk); rg=mix(rg,rr,rk); ao=mix(ao,ro,rk); dn*=1.0-rk; rn*=rk; }
  // ---- railway formation: trodden stone dust, darker with brake dust and oil toward the rails
  if(form>0.01){ vec3 fc=mix(col,vec3(dot(col,vec3(0.4,0.4,0.2)))*vec3(1.10,0.98,0.86),0.45)*(0.78+0.35*nB.g); fc=mix(fc,fc*vec3(0.70,0.60,0.52),smoothstep(0.35,0.7,nB.r)*0.5); col=mix(col,fc,form); }
  // ---- wetness
  float wv=max(wetT,uWet*0.75*(1.0-rk*0.5)); float pud=smoothstep(0.55,0.8,wv+(nA.r-0.5)*0.5); col*=mix(1.0,0.50,wv*0.85); rg=mix(rg,mix(0.42,0.12,pud),wv); dn*=1.0-0.75*pud;
  float cav=clamp(vFA.y,0.0,1.0); gAO=mix(1.0,ao,0.85)*cav; col*=mix(0.72,1.0,cav); diffuseColor.rgb=col; gRough=clamp(rg,0.08,1.0);
  { float nk=mix(1.15,0.55,k); vec3 T=normalize(vec3(gn.y,-gn.x,0.0)), Bn=cross(T,gn); vec3 gg=gn+(T*dn.x-Bn*dn.y)*nk+rn*1.5; ${low ? '' : `if(near2>0.0){ vec3 dx=dFdx(vP), dy=dFdy(vP), r1=cross(dy,gn), r2=cross(gn,dx); float dt=dot(dx,r1); vec3 gr=(dFdx(relief)*r1+dFdy(relief)*r2)*sign(dt)/max(abs(dt),1e-7); gr*=min(1.0,0.9/max(length(gr),1e-4)); gg-=gr*near2; }`}
    ${low ? '' : `float hl=smoothstep(0.02,0.35,slope)*smoothstep(80.0,400.0,vd); if(hl>0.01){ vec2 q=(texture(uNrm,vec3((p+uOrgM)/301.0,bi.y)).xy*2.0-1.0)*0.9+(texture(uNrm,vec3((p.yx+uOrgM.yx)/43.0,bi.y)).xy*2.0-1.0)*0.6; gg+=vec3(q.x,0.0,q.y)*hl*(0.35+0.5*rk); }`} gN=normalize(gg); }
`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;').replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.0)).xyz);').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=gAO; reflectedLight.indirectSpecular*=gAO*gAO;');
    }; return m;
  };
  const tile = ranges.map(make), ribbon = make(1e7);
  return {
    tile, ribbon, retune(t) { if (t === tier) return; tier = t; for (const m of [...tile, ribbon]) m.needsUpdate = true; },
    focus(c, x, z) {
      const o = c.origin, fx = o.x / DOMAIN, fz = o.z / DOMAIN; u.uDomI.value.set(Math.floor(fx), Math.floor(fz)); u.uDomF.value.set(fx - Math.floor(fx), fz - Math.floor(fz)); const f = (v: number, w: number) => (v / w) % (Math.PI * 2); u.uWarpPh.value.set(f(o.z, WARP[0]), f(o.z, WARP[1]), f(o.x, WARP[2]), f(o.x, WARP[3])); u.uOrgY.value = o.y; const md = (v: number) => v - Math.floor(v / 903) * 903; u.uOrgM.value.set(md(o.x), md(o.z)); /* 903 = 3*7*43: every rock scale repeats in it */ u.uFocus.value.set(x - o.x, z - o.z);
      SCALES.forEach(([s, r], i) => { const cs = Math.cos(r) / s, sn = Math.sin(r) / s, a = o.x * cs - o.z * sn, b = o.x * sn + o.z * cs; u.uOff.value[i].set(a - Math.floor(a), b - Math.floor(b)); });
      const ci = Math.floor(x / DOMAIN), cj = Math.floor(z / DOMAIN); let dirty = false, budget = 400; if (owner[0] === 1 << 30) budget = 1e9; for (let r = 0; r < 31 && budget > 0; r++) for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i += Math.abs(j - cj) === r ? 1 : Math.max(1, 2 * r)) { const t = (i & 63) + (j & 63) * 64; if (owner[t * 2] === i && owner[t * 2 + 1] === j) continue; owner[t * 2] = i; owner[t * 2 + 1] = j; const D = domainOf(i, j, biomeAt(x, z)); DT.set([BIOME_INDEX[D.biome], D.angByte, BIOMES[D.biome].field.size, 255], t * 4); dirty = true; budget--; } if (dirty) dom.needsUpdate = true;
    },
    dispose() { [alb, nrm, noise, field, dom, ...tile, ribbon].forEach((t) => t.dispose()); },
  };
}
