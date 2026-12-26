/** Terrain surface: farm parcels, soils, rock and railway bank in one MeshStandardMaterial, so lights, shadows, fog and env all apply.
 * Ground looks come from CC0 photo scans (docs/ASSET_SOURCES.md) packed in strips by blender/materials/ground_strip.py. */
import * as THREE from 'three';
import type { Ctx, Tier } from '../../core/contracts';
import { getFile } from '../../assets/files'; import { BlockStack, packs } from '../../assets/pictures';
import { hash2 } from '../../core/rng';
import { BIOMES, type LandId } from '../biomes';
import { BIOME_INDEX, BIOME_LIST, CROP_LOOKS, DOMAIN, PARCEL_GLSL, SLOTS, WARP, cropSlots, domainOf } from './fields';
import { GROUND_LAYERS } from './heightField';

/** Strip order. 0-7 are the biome weights of heightField, 8 is soil with creeping weeds (grows where soil and green grass meet), then rock. */
const LAYERS = [...GROUND_LAYERS, 'soil_weeds', 'rock_granite', 'rock_basalt', 'rock_sandstone'] as const, WEEDS = 8, ROCK0 = 9;
const FALLBACK: Record<string, string> = { soil_red: '#9a6442', soil_black: '#4c4138', grass_dry: '#a08a55', grass_green: '#66753a', paddy_mud: '#6a5a44', gravel: '#8b8074', sand: '#c2ab84', asphalt: '#5a5855', soil_weeds: '#6e5836', rock_granite: '#94867a', rock_basalt: '#5d5650', rock_sandstone: '#a9785a' };
/** Metres per repeat and rotation. 0 near, 1 mid, 2-4 noise, 5-6 the aerial photo that places grass and bare earth. */
const SCALES: [number, number][] = [[3.1, 0], [12.7, 0.62], [9.3, 0.4], [47, 1.1], [430, 0.75], [34, 0.9], [263, 2.1]];
/** How crops are drawn as standing blocks: heights tried down the view ray, per tier. */
const STEPS: Record<Tier, number[]> = { low: [], medium: [2.1, 1.25, 0.55], high: [2.5, 1.85, 1.3, 0.8, 0.4], ultra: [2.8, 2.3, 1.85, 1.45, 1.05, 0.7, 0.35] };

/** Four tiling fbm channels, 256 px. */
function noiseTexture(): THREE.DataTexture {
  const N = 256, d = new Uint8Array(N * N * 4), sm = (t: number) => t * t * (3 - 2 * t); for (let c = 0; c < 4; c++) { const f = new Float32Array(N * N); let amp = 1; for (let o = 0; o < 6; o++) { const P = 4 << o, S = N / P; if (S < 1) break; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / S, v = y / S, i = Math.floor(u), j = Math.floor(v), a = sm(u - i), b = sm(v - j), h = (p: number, q: number) => hash2((p % P) + c * 977 + o * 131, (q % P) + c * 53 + 7); f[y * N + x] += amp * ((h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b); } amp *= 0.55; } let lo = 1e9, hi = -1e9; for (const v of f) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < f.length; i++) d[i * 4 + c] = ((f[i] - lo) / (hi - lo)) * 255; }
  return tiling(new THREE.DataTexture(d, N, N));
}
function tiling<T extends THREE.Texture>(t: T): T { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; }
const srgb = (h: string) => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; };
/** The dev server lists public/ once, when it starts; pictures made later are still reachable by their folder. */
const file = (id: string) => getFile(`textures/${id}.webp`).catch((e) => (import.meta.env.DEV ? getFile(`public/textures/${id}.webp`) : Promise.reject(e)));
const picture = async (id: string) => createImageBitmap(new Blob([await file(id)], { type: 'image/webp' }), { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });

/** Photo strips into two texture arrays: colour + height, and normal xy + roughness + cavity. */
async function groundArrays(ctx: Ctx, tier: Tier) {
  const S = tier === 'low' ? 256 : tier === 'medium' ? 512 : Math.min(1024, ctx.quality.textureMax), n = LAYERS.length; let A = new Uint8Array(S * S * 4 * n), B = new Uint8Array(S * S * 4 * n); const mean = LAYERS.map(() => new THREE.Vector3()), lin = (v: number) => Math.pow(v / 255, 2.2);
  const cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d', { willReadFrequently: true })!; g.globalCompositeOperation = 'copy'; g.imageSmoothingQuality = 'high';
  try {
    const [a, nr, ro] = await Promise.all(['a', 'n', 'o'].map((k) => picture(`ground_${S > 512 ? 1024 : 512}_${k}`))), W = a.width, cut = (im: ImageBitmap, l: number) => { g.drawImage(im, 0, l * W, W, W, 0, 0, S, S); return g.getImageData(0, 0, S, S).data; };
    for (let l = 0; l < n; l++) { const o = l * S * S * 4, m = [0, 0, 0]; A.set(cut(a, l), o); const q = cut(nr, l); for (let i = 0; i < S * S * 4; i += 4) { B[o + i] = q[i]; B[o + i + 1] = q[i + 1]; A[o + i + 3] = q[i + 2]; } const r = cut(ro, l); for (let i = 0; i < S * S * 4; i += 4) { B[o + i + 2] = r[i]; B[o + i + 3] = r[i + 1]; } for (let i = 0; i < S * S; i += 7) for (let c = 0; c < 3; c++) m[c] += lin(A[o + i * 4 + c]); const k = Math.ceil((S * S) / 7); mean[l].set(m[0] / k, m[1] / k, m[2] / k); await new Promise((f) => setTimeout(f)); }
    for (const im of [a, nr, ro]) im.close();
  } catch (e) { console.warn('ground pictures', e); LAYERS.forEach((id, l) => { const c = srgb(FALLBACK[id]), o = l * S * S * 4; mean[l].set(lin(c[0]), lin(c[1]), lin(c[2])); for (let i = 0; i < S * S; i++) { A.set([c[0], c[1], c[2], 128], o + i * 4); B.set([128, 128, 230, 255], o + i * 4); } }); }
  // Phones: colour as the graphics chip's own blocks, a quarter of the memory. Relief stays exact. The plain bytes go once they are drawn from.
  const an = Math.min(ctx.quality.anisotropy, ctx.renderer.capabilities.getMaxAnisotropy()); if (tier !== 'ultra' && packs(ctx.renderer)) { const s = new BlockStack(S, n, true, an), size = S * S * 4; await Promise.all(LAYERS.map((_, l) => s.set(l, new Uint8ClampedArray(A.buffer.slice(l * size, (l + 1) * size) as ArrayBuffer), 'numbers', false))); A = new Uint8Array(0); const nrm = arr(B, false); nrm.onUpdate = () => { (nrm.image as { data: unknown }).data = null; nrm.onUpdate = null as never; }; B = new Uint8Array(0); return { alb: s.tex as THREE.Texture, nrm: nrm as THREE.Texture, mean }; }
  function arr(d: Uint8Array, color: boolean) { const t = tiling(new THREE.DataArrayTexture(d, S, S, n)); t.format = THREE.RGBAFormat; t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = Math.min(ctx.quality.anisotropy, ctx.renderer.capabilities.getMaxAnisotropy()); return t; }
  return { alb: arr(A, true) as THREE.Texture, nrm: arr(B, false) as THREE.Texture, mean };
}

/** Per biome, three rows of SLOTS + 1 texels: canopy colour + cover; second colour + row spacing; wet, ploughed, fallow, height / 4. The last texel of row 0 holds soil layer, rock layer, bund strength, water. */
function cropTable() {
  const nb = BIOME_LIST.length, W = SLOTS + 1, F = new Uint8Array(W * nb * 3 * 4);
  BIOME_LIST.forEach((b, bi) => {
    const gr = BIOMES[b].ground, w = (k: string) => (gr[k] ?? 0) * (k === 'grass_dry' ? 0.3 : 1), soil = ['soil_red', 'soil_black', 'paddy_mud', 'grass_dry'].reduce((p, k) => (w(k) > w(p) ? k : p)), rk = BIOMES[b].hills.rock;
    cropSlots(b).forEach((c, s) => { const L = CROP_LOOKS[c] ?? CROP_LOOKS.stubble; F.set([...srgb(L.color), L.cover * 255], (bi * 3 * W + s) * 4); F.set([...srgb(L.alt), (L.row / 3) * 255], ((bi * 3 + 1) * W + s) * 4); F.set([L.wet * 255, c === 'ploughed' ? 255 : 0, c === 'fallow' ? 255 : 0, (L.height / 4) * 255], ((bi * 3 + 2) * W + s) * 4); });
    F.set([(LAYERS as readonly string[]).indexOf(soil), ROCK0 + (rk === 'granite' ? 0 : rk === 'sandstone' || rk === 'laterite' ? 2 : 1), BIOMES[b].field.bunds ? 255 : 90, Math.min(1, BIOMES[b].water) * 255], (bi * 3 * W + SLOTS) * 4);
  });
  const t = new THREE.DataTexture(F, W, nb * 3); t.needsUpdate = true; return t;
}

const cs = SCALES.map(([s, r]) => [Math.cos(r) / s, Math.sin(r) / s]), f6 = (v: number) => v.toFixed(8);
const uv = (k: number, p = 'p') => `(mat2(${f6(cs[k][0])},${f6(cs[k][1])},${f6(-cs[k][1])},${f6(cs[k][0])})*${p}+uOff[${k}])`, back = (k: number, v: string) => { const [c, s] = [Math.cos(SCALES[k][1]), Math.sin(SCALES[k][1])]; return `(mat2(${f6(c)},${f6(-s)},${f6(s)},${f6(c)})*${v})`; };

const VERT = `
attribute float aM; attribute vec4 aN2; attribute vec4 aSA; attribute vec4 aG0; attribute vec4 aG1; attribute vec4 aTint; attribute vec4 aNn; uniform vec2 uFocus; uniform vec2 uMorph;
varying vec3 vP; varying vec4 vSA; varying vec4 vG0; varying vec4 vG1; varying vec4 vTn; varying vec3 vGN; varying vec2 vFA; float tMorph;`;

const pars = (low: boolean) => /* glsl */ `
precision highp sampler2DArray; uniform sampler2DArray uAlb; uniform sampler2DArray uNrm; uniform sampler2D uNoise; uniform sampler2D uMacro; uniform vec2 uOff[${SCALES.length}]; uniform vec3 uMean[${LAYERS.length}]; uniform float uOrgY; uniform vec2 uOrgM; uniform float uWet; uniform vec3 uCrop; uniform float uSnow;
varying vec3 vP; varying vec4 vSA; varying vec4 vG0; varying vec4 vG1; varying vec4 vTn; varying vec3 vGN; varying vec2 vFA; float gAO; float gRough; vec3 gN;
${PARCEL_GLSL}
struct Lay { vec3 c; float h; vec2 n; float r; float o; };
/* One ground set. Near by, patches of it change to a turned copy of about the same size, so the repeat never lines up; far away a copy four times larger takes over. Mostly one or two reads. */
Lay lay(int L, vec2 p, float k, float nz){ float l=float(L), far=smoothstep(0.35,0.85,k), t=smoothstep(0.45,0.58,nz), fine=L==5?2.0:1.0; /* whole numbers only, or the ground jumps when the origin moves */ vec3 w=vec3((1.0-far)*(1.0-t),(1.0-far)*t,far); vec4 a=vec4(0.0), b=vec4(0.0);
  if(w.x>0.01){ vec2 u=${uv(0)}*fine; a=texture(uAlb,vec3(u,l))*w.x; b=texture(uNrm,vec3(u,l))*w.x; }
  if(w.y+w.z>0.01){ vec2 u=${uv(1)}*fine; if(w.y>0.01){ a+=texture(uAlb,vec3(u*3.0,l))*w.y; vec4 q=texture(uNrm,vec3(u*3.0,l)); q.xy=${back(1, '(q.xy-0.5)')}+0.5; b+=q*w.y; }
    if(w.z>0.01){ a+=texture(uAlb,vec3(u,l))*w.z; vec4 q=${low ? 'vec4(0.5,0.5,0.9,1.0)' : `texture(uNrm,vec3(u,l)); q.xy=${back(1, '(q.xy-0.5)')}+0.5`}; b+=q*w.z; } }
  float ws=w.x+w.y+w.z; a/=ws; b/=ws;
  Lay o; o.c=L==2?mix(vec3(dot(a.rgb,vec3(0.3,0.59,0.11))),a.rgb,0.62)*vec3(0.96,0.95,0.98):a.rgb; o.h=a.a; o.n=b.xy*2.0-1.0; o.r=L==7?b.z:mix(b.z,1.0,0.65); o.o=b.w; return o; }
/* How tall the crop, or the hedge on its boundary, stands at a parcel point. */
float standing(Par e, out float hedge){ int s=int(e.t*32.0); float h=texelFetch(uFieldTex,ivec2(s,e.biome*3+2),0).a*4.0; h*=smoothstep(0.35,1.1,e.edge)*(0.9+0.2*sin(e.q.x*0.31+e.rnd*9.0)*sin(e.q.y*0.23)); float w=sin(e.q.x*0.083+e.rnd*20.0)+sin(e.q.y*0.071+e.rnd*7.0)+0.6*sin((e.q.x+e.q.y)*0.37); hedge=(1.0-smoothstep(0.5,1.6,e.edge))*step(1.9,e.path)*smoothstep(0.55,1.1,w)*(0.75+0.45*sin(e.q.x*0.9+w*5.0)+0.45*sin(e.q.y*1.1+w*3.0)); return max(h,hedge); }
vec3 toward(vec3 c, vec3 mean, vec3 goal, float k){ return mix(c, c/max(mean,vec3(0.01))*goal, k); }
`;

const body = (tier: Tier) => { const low = tier === 'low', hi = tier === 'high' || tier === 'ultra', steps = STEPS[tier]; return /* glsl */ `
  vec2 p0=vP.xz, p=p0, gx=dFdx(p0), gy=dFdy(p0); float vd=length(vViewPosition), foot2=length(gx)+length(gy); vec3 gn=normalize(vGN); float slope=1.0-gn.y;
  float field=vSA.x, rock=vSA.y, sand=vSA.z, wet=vSA.w, form=vFA.x; vec3 tint=vTn.rgb; float veg=vTn.a;
  // ---- crops standing on the land: follow the view ray down through them, so near plots hide what lies behind
  Par pr; float topness=1.0, crop3=0.0, hedge=0.0; bool hit=false;
  ${steps.length ? `{ float dn=cameraPosition.y-vP.y; vec2 to=p0-cameraPosition.xz; float hd=length(to); if(field>0.4&&dn>0.8&&vd>uCrop.x&&vd<uCrop.z){ vec2 dir=to/hd; float g=dn/hd-dot(gn.xz,dir)/max(gn.y,0.2); vec2 o=dir/max(g,0.013); float up=smoothstep(uCrop.x,uCrop.y,vd)*(1.0-smoothstep(uCrop.z*0.6,uCrop.z,vd)); float before=0.0; const float Z[${steps.length}]=float[${steps.length}](${steps.map((z) => z.toFixed(3)).join(',')});
    for(int i=0;i<${steps.length};i++){ float z=Z[i]*up; Par e=parcel(p0-o*z); float hg, h=standing(e,hg)*up; if(h>=z){ hit=true; pr=e; p=p0-o*z; hedge=hg*up>=z&&hg>0.0?1.0:0.0; crop3=1.0; topness=i>0&&before<z?mix(0.42,0.86,clamp(z/max(h,0.1),0.0,1.0)):1.0; break; } before=h; } } }` : ''}
  if(!hit) pr=parcel(p);
  float k=smoothstep(14.0,85.0,vd); vec4 nA=texture2D(uNoise,${uv(2)}), nB=texture2D(uNoise,${uv(3)}), nC=texture2D(uNoise,${uv(4)}); vec3 M1=texture2D(uMacro,${uv(5)}).rgb, M2=texture2D(uMacro,${uv(6)}).rgb;
  form=smoothstep(0.18,0.82,form+(M1.b+nA.g-1.0)*0.9*form*(1.0-form)*4.0);
  ivec2 ft=ivec2(int(pr.t*32.0),pr.biome*3); vec4 cr=texelFetch(uFieldTex,ft,0), ca=texelFetch(uFieldTex,ft+ivec2(0,1),0), cw=texelFetch(uFieldTex,ft+ivec2(0,2),0), bi=texelFetch(uFieldTex,ivec2(32,pr.biome*3),0)*255.0; cr.rgb=pow(cr.rgb,vec3(2.2)); ca.rgb=pow(ca.rgb,vec3(2.2));
  float fm=smoothstep(0.45,0.55,field+(nA.r-0.5)*0.35), farm=fm*(1.0-cw.z), big=smoothstep(30.0,160.0,vd), far=smoothstep(140.0,700.0,vd);
  // where grass grows and where earth lies bare, from an aerial photo at two sizes
  float grow0=mix(M1.g,M2.g,0.35+0.35*far), plot=fm*(pr.rnd-0.5), gm1=smoothstep(0.34,0.66,grow0+(nB.b-0.5)*0.35+(veg-0.35)*0.22+plot*0.34);
  float shade=mix(0.86+0.28*M1.r,0.72+0.56*M2.r,0.35+0.4*far)*(0.84+0.32*nC.r); vec3 warm=mix(vec3(1.06,0.98,0.90),vec3(0.95,1.02,0.99),nC.g);
  vec3 col=vec3(0.0), gm=vec3(0.0); vec2 dn=vec2(0.0); float rg=0.9, ao=1.0, wetT=wet, relief=0.0; Lay G; G.c=vec3(0.0); G.n=vec2(0.0); G.r=0.9; G.o=1.0; G.h=0.5;
  // footpaths: smooth winding lines people have worn across fields and scrub
  float foot=0.0; { vec2 a=p.yy/vec2(173.0,311.0)+uWarpPh.xy, b=p.xx/vec2(197.0,283.0)+uWarpPh.zw; float S=sin(a.x)+0.8*sin(a.y)+sin(b.x)+0.8*sin(b.y)+(nB.r-0.5)*0.030; vec2 gs=vec2(cos(b.x)/197.0+0.8*cos(b.y)/283.0,cos(a.x)/173.0+0.8*cos(a.y)/311.0); float gl=length(gs), dd=abs(fract(S/1.15)-0.5)*1.15/max(gl,1e-4), pxw=clamp(foot2*0.5,0.01,3.0); foot=(1.0-smoothstep(0.24,0.42+pxw,dd+(nA.g-0.5)*0.26))*smoothstep(0.0022,0.0045,gl)*min(1.0,0.75/pxw)*(1.0-form)*(1.0-wet)*(1.0-crop3); }
  // ---- natural ground: the two strongest kinds, the higher grain of each showing through the other
  if(farm<0.995||pr.path<4.0||foot>0.01||form>0.0){
    float wt[9]; float soils=vG0.x+vG0.y+0.6*vG1.y; /* red and black soil part company over hundreds of metres, never in puddles */ float two=vG0.x+vG0.y, redder=smoothstep(0.40,0.60,vG0.x/max(two,1e-3)+(nC.b-0.5)*0.75); wt[0]=two*redder*(1.45-gm1)*(0.6+0.8*nB.r); wt[1]=two*(1.0-redder)*(1.45-gm1)*(0.6+0.8*nB.r); wt[2]=(vG0.z*0.9+0.42*soils)*(0.22+1.6*gm1)*(1.0-0.5*form)+(1.0-form)*smoothstep(0.1,0.5,slope)*0.4*nB.a; wt[3]=vG0.w*(0.25+1.8*gm1)*(1.0-0.5*form); wt[4]=vG1.x*(0.6+0.8*nB.g); wt[5]=vG1.y*(1.5-gm1)*(0.3+1.4*nA.b)+form*1.25; wt[6]=vG1.z+sand*3.0*(0.75+0.5*nA.a); wt[7]=vG1.w*smoothstep(0.35,0.6,nB.r)*1.2; float scree=0.0; if(slope>0.09&&rock>0.08){ float screeN=texture2D(uNoise,vec2((abs(gn.x)>abs(gn.z)?p.y+uOrgM.y:p.x+uOrgM.x)/43.0,(vP.y+uOrgY)/260.0)).g; scree=smoothstep(0.10,0.22,slope)*(1.0-smoothstep(0.42,0.6,slope))*smoothstep(0.5,0.68,screeN*0.6+nB.r*0.25+rock*0.3)*smoothstep(0.1,0.5,rock)*(1.0-form)*(1.0-0.7*smoothstep(0.5,0.8,veg)); wt[5]+=3.2*scree; } wt[8]=1.7*min(soils,vG0.w*1.5)*(1.0-abs(gm1-0.5)*1.2)*(1.0-form);
    { float edge=smoothstep(0.03,0.45,form); wt[3]*=1.0-0.9*edge; wt[8]*=1.0-0.8*edge; wt[2]*=1.0-0.85*edge; wt[5]+=0.9*edge; wt[0]*=1.0-0.75*edge; wt[1]*=1.0-0.6*edge; wt[4]*=1.0-0.8*edge; } /* no lawn or bare field soil on the shoulder of the bank */
    int I=0, J=1; float a=-1.0, b=-1.0; for(int i=0;i<9;i++){ float w=wt[i]; if(w>a){ b=a; J=I; a=w; I=i; } else if(w>b){ b=w; J=i; } }
    G=lay(I,p,k,nA.r); gm=uMean[I]; float grassy=I==2||I==3?1.0:I==8?0.8:0.0; float d=(a-b)/max(a+b,1e-3); if(d<0.5){ Lay q=lay(J,p,k,nA.g); float s=0.05+0.30*k, x=(q.h-G.h)*(0.95-0.5*k)+(nA.b-0.5)*0.30+(M1.b-0.5)*0.55-d*2.4, w=smoothstep(-s,s,x); G.c=mix(G.c,q.c,w); G.n=mix(G.n,q.n,w); G.r=mix(G.r,q.r,w); G.o=mix(G.o,q.o,w)*(1.0-0.35*(1.0-k)*exp(-abs(x)*14.0)*step(x,0.0)); gm=mix(gm,uMean[J],w); grassy=mix(grassy,J==2||J==3?1.0:J==8?0.8:0.0,w); }
    G.c=toward(G.c,gm,tint,0.28*(1.0-sand)*(1.0-form*0.6)*(1.0-0.85*grassy)); G.c*=mix(1.0,shade,1.0-0.5*form)*warm*(1.0-0.24*plot)*mix(1.0,0.62+0.80*G.h,0.65-0.35*k)*(0.88+0.22*grassy); { float mx=max(G.c.r,G.c.g), st2=1.0-min(G.c.b,G.c.g)/max(mx,1e-4); G.c=mix(vec3(dot(G.c,vec3(0.3,0.59,0.11))),G.c,1.0-0.55*smoothstep(0.62,0.95,st2)); } /* red earth is dusty by December, never orange paint */ float wild=(1.0-form)*(1.0-sand*0.8)*(1.0-wet);
    // forest floor: leaf litter and shade, browner than open grass
    { float wd=smoothstep(0.42,0.78,veg)*wild*(1.0-farm); G.c*=mix(vec3(1.0),vec3(0.62,0.60,0.54),wd*(0.65+0.35*nA.g)); }
    // scrub from afar: dark crowns with their own shade, thick where the photo shows growth
    { float sp=mix(M1.b,M2.b,0.5*far), cl=smoothstep(0.50,0.36,sp-(gm1-0.5)*0.22-(veg-0.4)*0.30); vec3 bush=mix(vec3(0.052,0.058,0.022),vec3(0.115,0.108,0.042),nA.a)*(0.7+0.6*nC.g); G.c=mix(G.c,bush,cl*wild*(1.0-farm)*mix(0.06,0.72,smoothstep(50.0,260.0,vd))*smoothstep(0.03,0.25,veg)); }
    G.c=mix(G.c,mix(gm,tint,0.35)*vec3(1.22,1.17,1.10)*(0.75+0.5*G.h)*(0.85+0.3*nA.r),foot*0.75); col=G.c; dn=G.n; rg=G.r; ao=G.o; }
  // ---- cultivated land
  if(fm>0.01){ int sl=int(bi.x+0.5); Lay q; vec3 sm=uMean[sl]; float ed=pr.edge; vec2 ax=pr.across>0.5?pr.cs:vec2(-pr.cs.y,pr.cs.x), rd=pr.across>0.5?pr.q.xy:pr.q.yx; /* paddy land is cut again into small level beds */ if(bi.z>200.0&&ca.w>0.01&&ca.w*3.0<0.35){ vec2 bed=vec2(16.0,27.0)+9.0*pr.rnd, t=0.5*bed-abs(fract(rd/bed+pr.rnd+vec2(0.0,0.37)*floor(rd.x/bed.x+pr.rnd))-0.5)*bed; ed=min(ed,min(t.x,t.y)+0.12); } float aa=clamp(fwidth(ed),0.02,foot2*0.8+0.02), sp=max(ca.w*3.0,0.2), fwr=abs(dot(gx,ax))+abs(dot(gy,ax));
    float wob=(nB.r-0.5)*1.2, ph=(rd.x+wob*0.35)/sp, rf=ca.w>0.01?1.0-smoothstep(0.14,0.45,fwr/sp):0.0, rw=0.5+0.5*cos(6.2831853*ph), hl2=smoothstep(0.8,4.2,ed+(nB.b-0.5)*3.0); rf*=0.25+0.75*hl2;
    // canopy: rows, thin and thick spots, streaks along the rows that carry far beyond the point where single rows blur
    vec3 st=texture2D(uMacro,vec2(rd.x/9.0,rd.y/31.0)+pr.rnd*vec2(7.3,3.1)).rgb; float strip=0.5+0.5*cos(6.2831853*rd.x/7.4+pr.rnd*6.0), sf=1.0-smoothstep(0.2,0.5,fwr/7.4), grow=clamp(0.62+0.75*(nB.g-0.5)+0.45*(st.r-0.5)+0.25*(pr.rnd-0.5),0.0,1.2);
    float cov=cr.w*mix(1.0,smoothstep(0.12,0.62,rw+0.35*(nA.a-0.5)+(cr.w-0.62)*1.1),rf)*smoothstep(0.05,0.45,grow+cr.w*0.35-0.2); cov*=mix(0.50,1.0,hl2)*(1.0-0.75*smoothstep(0.63,0.76,nB.a*0.5+nA.g*0.3+nC.r*0.2)); cov=mix(cov,max(cov,0.86),crop3);
    float tw=abs(fract((rd.x+wob*0.3)/9.4+pr.rnd)-0.5)*9.4, trk=(1.0-smoothstep(0.14,0.30,abs(tw-0.78)))*(1.0-smoothstep(0.12,0.45,fwr))*step(cw.x,0.2)*(1.0-crop3); cov*=1.0-0.7*trk;
    /* turned earth is clods, so it borrows the stony scan in the colour of the soil */ if(cov<0.93){ int s2=cw.y>0.5?5:sl; q=lay(s2,p,k,nA.b); if(s2!=sl){ float l=dot(q.c,vec3(0.33))/dot(uMean[5],vec3(0.33)); q.c=sm*l*l; } } else { q.c=sm; q.n=vec2(0.0); q.r=0.9; q.o=1.0; q.h=0.5; }
    vec3 soil=toward(q.c,sm,mix(sm,tint,0.5),0.5)*(0.78+0.40*nC.b)*mix(1.0,0.74,cw.y)*mix(1.0,shade,0.8); soil*=1.0-0.24*trk; soil*=mix(1.0,0.72+0.5*rw,rf*(0.35+0.65*cw.y)); vec2 fn=q.n; float fr=q.r, fo=q.o;
    if(cov>0.02){ int cl=cr.w>0.7?3:cw.a<0.12?2:${WEEDS}; float cz=k>0.5?1.0:0.0; vec2 cu=cz>0.5?${uv(1)}:${uv(0)}; vec4 ct=texture(uAlb,vec3(cu,float(cl))); vec3 cm=uMean[cl]; float lum=dot(ct.rgb,vec3(0.33))/dot(cm,vec3(0.33)); vec3 can=mix(cr.rgb,ca.rgb,clamp(pr.rnd*0.9+(nB.b-0.5)*0.9+(st.g-0.5)*0.5,0.0,1.0)); can*=mix(vec3(1.0),vec3(1.28,1.10,0.74),0.5*smoothstep(0.48,0.72,nC.r*0.6+nB.g*0.4));
      can=can*0.9*mix(1.0,lum,0.85)*mix(vec3(1.0),ct.rgb/cm/max(lum,0.05),0.35)*(0.66+0.6*grow)*(0.92+0.16*strip*sf)*(0.72+0.56*mix(st.b,0.5,0.4*(1.0-big))); can*=mix(1.0,0.58+0.55*rw,rf*0.8);
      ${low ? '' : `fn=mix(fn,texture(uNrm,vec3(cu,float(cl))).xy*2.0-1.0,cov);`} float cc=smoothstep(0.25,0.60,cov+(ct.a-0.5)*0.55*(1.0-k)); cc=mix(cc,cov,k); soil=mix(soil*(1.0-0.30*cc),can,clamp(cc,0.0,0.97)); fr=mix(fr,0.88,cc); fo=mix(fo,0.75+0.25*ct.a,cc); }
    vec3 fc=soil; fn+=ax*(sin(6.2831853*ph)*rf*mix(0.34,0.14,cr.w)*(1.0-0.5*smoothstep(25.0,110.0,vd)));
    fc=mix(fc,sm*mix(vec3(1.0),tint/max(sm,vec3(0.02)),0.35)*vec3(1.2,1.15,1.08)*(0.8+0.35*nA.r),foot*0.8); cov*=1.0-foot; float fwt=cw.x*(1.0-cov*0.75)*smoothstep(0.35,0.6,nB.a+0.1);
    // bund: a low earthen wall with grass; widened by the pixel footprint so it never crawls
    float bh=0.30+0.24*(bi.z/255.0), bn=1.0-smoothstep(bh-aa,bh+0.18+aa,ed+(nA.r-0.5)*0.42+(M1.b-0.5)*0.3); bn*=mix(1.0,clamp(1.4/(1.0+aa*1.2),0.0,1.0),step(0.4,aa))*(1.0-crop3); vec3 bc=mix(soil*1.12,mix(vec3(0.20,0.175,0.075),vec3(0.10,0.125,0.040),smoothstep(0.3,0.7,gm1*0.6+cw.x*0.5))*(0.6+0.8*nA.g),0.35+0.5*nA.b); fc=mix(fc,bc*mix(0.75,1.1,smoothstep(0.0,0.5,abs(ed))),bn); fwt*=1.0-bn; fc*=1.0-0.34*(1.0-smoothstep(bh,bh+0.7,ed))*(1.0-bn)*(1.0-smoothstep(0.3,1.0,aa)); relief+=(bn*0.26+0.05*rw*rf)*fm*(1.0-smoothstep(0.15,0.5,aa));
    { vec3 hc=mix(vec3(0.070,0.085,0.033),vec3(0.165,0.155,0.066),nA.g)*(0.45+1.1*M1.b); fc=mix(fc,hc,hedge*0.94); }
    fc*=topness;
    // cart track between neighbourhoods: two pale ruts and a strip of grass
    float pw=(1.0-smoothstep(1.5,2.1+aa,pr.path+(nA.a-0.5)*0.5))*(1.0-crop3), rut=smoothstep(0.35,0.75,abs(pr.path-0.05)); vec3 pc=mix(G.c*0.85,sm*vec3(1.32,1.25,1.17)*(0.7+0.6*G.h)*(0.85+0.3*nA.r),rut*(0.55+0.4*nB.a)); fc=mix(fc,pc,pw*0.9); relief-=pw*rut*0.07; fwt=max(fwt,1.3*smoothstep(0.60,0.66,nB.g*0.55+nA.b*0.45)*pw*rut*smoothstep(0.25,0.5,vG0.w+vG1.x+vSA.w));
    // irrigation channel beside some tracks where there is water to carry
    float ch=0.0; if(bi.w>25.0&&fract(pr.cs.x*37.7)<0.25+bi.w*0.0016){ float c=abs(pr.path-2.05); ch=(1.0-smoothstep(0.42,0.60+aa,c))*(1.0-crop3)*min(1.0,0.9/(0.3+aa)); float wc=1.0-smoothstep(0.24,0.32+aa,c); fc=mix(fc,mix(vec3(0.24,0.22,0.19)*(0.7+0.5*nA.r),vec3(0.035,0.042,0.032),wc),ch); fwt=max(fwt*(1.0-ch),1.4*wc*ch); relief-=0.2*wc*ch*(1.0-smoothstep(0.15,0.5,aa)); }
    float f2=farm; if(cw.z>0.5) f2=max(max(max(bn*0.7,pw*0.9),hedge),ch)*fm; col=mix(col,fc,f2); dn=mix(dn,fn,f2); rg=mix(rg,fr,f2); ao=mix(ao,fo,f2); wetT=max(wetT,fwt*f2); }
  // ---- rock, triplanar
  float elev=vP.y+uOrgY, high=smoothstep(560.0,760.0,elev)*step(uSnow,9000.0), bandN=0.0;
  bool hilly=slope>0.03||rock>0.05; if(hilly){ float yt=elev+(nC.r-0.5)*34.0+(nB.g-0.5)*7.0; bandN=texture2D(uNoise,vec2(0.37,yt/118.0)).r*0.55+texture2D(uNoise,vec2(0.11,yt/27.0)).g*0.45; }
  vec3 rn=vec3(0.0); float rk=!hilly?0.0:smoothstep(0.34,0.72,rock*0.62+slope*1.55*smoothstep(0.02,0.3,rock+0.1)+(nA.b*0.3+M1.r*0.45+nB.a*0.35-0.55)*0.8+(bandN-0.5)*0.9*smoothstep(0.08,0.3,slope)-veg*0.12)*(1.0-form);
  if(rk>0.01){ float rl=bi.y; vec3 W=pow(abs(gn),vec3(${hi ? '4.0' : '7.0'})); W/=W.x+W.y+W.z; W=max(W-${hi ? '0.02' : '0.12'},0.0); W/=W.x+W.y+W.z; float Yy=elev; vec2 q0=p0+uOrgM; vec3 rc=vec3(0.0); float rr=0.0, ro=0.0, away=step(170.0,vd), fk=mix(0.30+0.6*smoothstep(30.0,170.0,vd),0.30+0.45*smoothstep(0.35,0.65,nC.a),away); /* every scale divides 903 m, where the origin wraps */ float R1=mix(1.0/7.0,1.0/43.0,away), R2=mix(1.0/43.0,1.0/129.0,away);
    for(int i=0;i<3;i++){ float w=i==0?W.y:i==1?W.x:W.z; if(w<=0.0) continue; vec2 u=i==0?q0:i==1?vec2(q0.y,Yy):vec2(q0.x,Yy); vec4 a1=texture(uAlb,vec3(u*R1,rl)), a2=texture(uAlb,vec3(u.yx*vec2(-1.0,1.0)*R2,rl)), a=mix(a1,a2,fk), b=${hi ? 'mix(texture(uNrm,vec3(u*R1,rl)),vec4(0.5,0.5,0.8,0.9),fk*0.5)' : 'texture(uNrm,vec3(u*R1,rl))'}; vec2 t=(b.xy*2.0-1.0)*(1.0-0.55*away); rc+=a.rgb*(0.55+0.9*a2.a)*w; rn+=(i==0?vec3(t.x,0.0,t.y):i==1?vec3(0.0,t.y,t.x):vec3(t,0.0))*w; rr+=b.z*w; ro+=b.w*w; }
    float bandK=rl>${ROCK0}.5?1.0:0.35+0.55*high; rc*=mix(1.0,0.50+1.0*smoothstep(0.28,0.72,bandN),bandK); rc=mix(rc,vec3(dot(rc,vec3(0.33)))*vec3(1.02,0.98,0.92),0.22+0.28*high)*(1.0-0.22*high);
    float across=abs(gn.x)>abs(gn.z)?q0.y:q0.x, streak=texture2D(uNoise,vec2(across/21.0,Yy/160.0)).b, seep=smoothstep(0.66,0.80,texture2D(uNoise,vec2(across/43.0,Yy/430.0)).r)*smoothstep(0.22,0.45,slope); rc*=mix(1.0,0.62+0.7*streak,smoothstep(0.25,0.6,slope)); rc*=(0.86+0.3*nC.g)*(0.8+0.4*M2.r); rc=mix(rc,rc*vec3(0.36,0.38,0.34),seep*0.8); rr=mix(rr,0.35,seep*0.7);
    /* grass and moss hold on every ledge and in the cracks */ float ledge=smoothstep(0.50,0.66,nB.b*0.45+(1.0-bandN)*0.35+M1.g*0.30)*(1.0-smoothstep(0.42,0.75,slope)); vec3 lg=mix(vec3(0.20,0.165,0.075),vec3(0.075,0.085,0.034),smoothstep(0.35,0.75,veg+nA.g*0.3-0.15))*(0.7+0.6*nA.r); rc=mix(rc,lg,ledge*0.8);
    col=mix(col,rc,rk); rg=mix(rg,rr,rk); ao=mix(ao,ro,rk); dn*=1.0-rk; rn*=rk; }
  // ---- forest seen from afar: crowns with lit tops and dark gaps, where the ground is wooded. Real trees stand in it; this fills the distance between them.
  float fst=smoothstep(0.40,0.72,veg+(nB.g-0.5)*0.35)*(1.0-farm)*(1.0-form)*(1.0-0.75*smoothstep(0.45,0.8,rk*slope*2.0))*smoothstep(90.0,420.0,vd);
  if(fst>0.01){ float cz=texture2D(uNoise,(p0+uOrgM)/43.0).r*0.55+texture2D(uNoise,(p0+uOrgM).yx/21.5).g*0.45, afar=smoothstep(450.0,1700.0,vd); /* single crowns repeat in rows on a far slope: there larger, crossed patterns take over */ if(afar>0.0) cz=mix(cz,texture2D(uNoise,(p0+uOrgM)/129.0+M1.rg*0.35).g*0.45+texture2D(uNoise,(p0+uOrgM).yx/301.0+M1.gb*0.3).r*0.55,afar*0.92); float crown=mix(smoothstep(0.34,0.68,cz),0.5,afar*0.3); vec3 cA=high>0.5?mix(vec3(0.036,0.050,0.026),vec3(0.030,0.043,0.031),smoothstep(1500.0,2100.0,elev)):mix(vec3(0.050,0.062,0.021),vec3(0.082,0.078,0.030),nC.g*0.8), cB=high>0.5?mix(vec3(0.090,0.105,0.045),vec3(0.066,0.088,0.056),smoothstep(1500.0,2100.0,elev)):mix(vec3(0.105,0.125,0.042),vec3(0.165,0.140,0.058),smoothstep(0.45,0.75,nB.b*0.6+nC.r*0.4)); vec3 fcz=mix(cA*0.55,cB,crown)*(0.75+0.5*M2.g); col=mix(col,fcz,fst*0.92); rg=mix(rg,0.92,fst); ao=mix(ao,0.55+0.45*crown,fst); rn*=1.0-0.8*fst;
    ${low ? '' : 'vec2 cg=vec2(texture2D(uNoise,(p0+uOrgM+vec2(2.2,0.0))/43.0).r,texture2D(uNoise,(p0+uOrgM+vec2(0.0,2.2))/43.0).r)-texture2D(uNoise,(p0+uOrgM)/43.0).r; rn-=vec3(cg.x,0.0,cg.y)*2.6*fst*(1.0-smoothstep(900.0,2600.0,vd));'} }
  // ---- snow on the high ridges: more on slopes that face away from the sun, none on walls or under trees
  if(elev>uSnow-900.0){ float sl=uSnow+(nC.r-0.5)*420.0+(M2.r-0.5)*260.0+(nB.r-0.5)*90.0+gn.z*330.0, sn=smoothstep(-60.0,150.0,elev-sl)*(1.0-smoothstep(0.30,0.52,slope+(nB.g-0.5)*0.25))*(1.0-0.72*fst)*(1.0-form); if(sn>0.01){ col=mix(col,vec3(0.80,0.84,0.90)*(0.9+0.12*nA.r),sn); rg=mix(rg,0.62,sn); rn*=1.0-0.75*sn; dn*=1.0-0.8*sn; ao=mix(ao,1.0,sn*0.7); } }
  // ---- railway formation: trodden stone dust, darker with brake dust and oil toward the rails
  if(form>0.01){ vec3 fc=mix(col,vec3(dot(col,vec3(0.4,0.4,0.2)))*vec3(1.10,0.98,0.86),0.45)*(0.78+0.35*nB.g); fc=mix(fc,fc*vec3(0.70,0.60,0.52),smoothstep(0.35,0.7,nB.r)*0.5); col=mix(col,fc,form); }
  // ---- wetness
  float wv=max(wetT,uWet*0.75*(1.0-rk*0.5)), pud=smoothstep(0.55,0.8,wv+(nA.r-0.5)*0.5); col*=mix(1.0,0.50,wv*0.85); rg=mix(rg,mix(0.42,0.12,pud),wv); dn*=1.0-0.75*pud;
  float cav=clamp(vFA.y,0.0,1.0); gAO=mix(1.0,ao,0.9)*cav; col*=mix(0.72,1.0,cav)*mix(1.0,0.55+0.45*ao,0.5); diffuseColor.rgb=max(col,vec3(0.002)); gRough=clamp(rg,0.08,1.0);
  { float nk=mix(1.35,0.75,k), near2=1.0-smoothstep(45.0,130.0,vd); vec3 T=normalize(vec3(gn.y,-gn.x,0.0)), Bn=cross(T,gn); vec3 gg=gn+(T*dn.x-Bn*dn.y)*nk+rn*1.15; ${low ? '' : `if(near2>0.0&&!hit){ vec3 dx=dFdx(vP), dy=dFdy(vP), r1=cross(dy,gn), r2=cross(gn,dx); float dt=dot(dx,r1); vec3 gr=(dFdx(relief)*r1+dFdy(relief)*r2)*sign(dt)/max(abs(dt),1e-7); gr*=min(1.0,0.9/max(length(gr),1e-4)); gg-=gr*near2; }
    float hl=smoothstep(0.02,0.35,slope)*smoothstep(80.0,400.0,vd); if(hl>0.01){ vec2 q=(texture(uNrm,vec3((p0+uOrgM)/301.0,bi.y)).xy*2.0-1.0)*1.3; vec2 q2=(texture(uNrm,vec3((p0+uOrgM).yx/129.0,bi.y)).xy*2.0-1.0); gg+=(vec3(q.x,0.0,q.y)*(0.30+0.4*rk)+vec3(q2.y,0.0,q2.x)*0.30)*hl*(1.0-0.5*fst); }`} gN=normalize(gg); }
`; };

export interface TerrainMaterials { tile: THREE.MeshStandardMaterial[]; ribbon: THREE.MeshStandardMaterial; focus(ctx: Ctx, x: number, z: number): void; /** recompile for a new quality tier */ retune(t: Tier): void; dispose(): void }
export async function createTerrainMaterials(ctx: Ctx, ranges: number[], biomeAt: (x: number, z: number) => LandId): Promise<TerrainMaterials> {
  let tier = ctx.quality.tier; const noise = noiseTexture(), blank = () => tiling(new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1));
  const [{ alb, nrm, mean }, macro] = await Promise.all([groundArrays(ctx, tier), picture('ground_macro').then((b) => { const t = tiling(new THREE.Texture(b)); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 2; return t as THREE.Texture; }).catch(() => blank() as THREE.Texture)]), field = cropTable();
  const DT = new Uint8Array(64 * 64 * 4), dom = new THREE.DataTexture(DT, 64, 64); dom.needsUpdate = true; const owner = new Int32Array(64 * 64 * 2).fill(1 << 30);
  /** Plants stand as models up to about this far; painted crops rise where those thin out. Third number: where they lie flat again. */
  const crop = new THREE.Vector3(), cropRange = () => { const r = 22 + ctx.quality.grassRange * 1.05; crop.set(r * 0.42, r * 0.85, 1500); }; cropRange();
  const u = { uAlb: { value: alb }, uNrm: { value: nrm }, uNoise: { value: noise }, uMacro: { value: macro }, uCrop: { value: crop }, uFieldTex: { value: field }, uDomTex: { value: dom }, uDomI: { value: new THREE.Vector2() }, uDomF: { value: new THREE.Vector2() }, uWarpPh: { value: new THREE.Vector4() }, uOff: { value: SCALES.map(() => new THREE.Vector2()) }, uMean: { value: mean }, uOrgY: { value: 0 }, uOrgM: { value: new THREE.Vector2() }, uSnow: { value: 1e6 }, uFocus: { value: new THREE.Vector2() }, uWet: ctx.uniforms.uWet };
  const make = (range: number) => {
    const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, dithering: true }), morph = { value: new THREE.Vector2(range * 0.84, range * 0.98) }; m.name = 'terrain'; m.userData.morph = morph; m.customProgramCacheKey = () => `terrain-${tier}`;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, u, { uMorph: morph });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>${VERT}`)
        .replace('#include <beginnormal_vertex>', `{ vec3 w0=(modelMatrix*vec4(position,1.0)).xyz; tMorph=smoothstep(uMorph.x,uMorph.y,distance(w0.xz,uFocus)); } vec3 objectNormal=normalize(mix(aNn.xyz,aN2.xyz,tMorph));`)
        .replace('#include <begin_vertex>', `vec3 transformed=vec3(position.x,mix(position.y,aM,tMorph),position.z); vP=(modelMatrix*vec4(transformed,1.0)).xyz; vSA=aSA; vG0=aG0; vG1=aG1; vTn=aTint; vGN=objectNormal; vFA=vec2(aN2.w,aNn.w);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${pars(tier === 'low')}`).replace('#include <map_fragment>', body(tier))
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gRough;').replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.0)).xyz);').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=gAO; reflectedLight.indirectSpecular*=gAO*gAO;');
    }; return m;
  };
  const tile = ranges.map(make), ribbon = make(1e7);
  return {
    tile, ribbon, retune(t) { cropRange(); if (t === tier) return; tier = t; for (const m of [...tile, ribbon]) m.needsUpdate = true; },
    focus(c, x, z) {
      { const m = new Date(c.env.timeMs).getMonth(); u.uSnow.value = c.env.lat > 29 ? [2100, 1950, 2500, 3000, 3600, 4300, 4700, 4700, 4500, 3900, 3200, 2380][m] : 1e6; } // about where snow lies on open ground, month by month (artistic)
      const o = c.origin, fx = o.x / DOMAIN, fz = o.z / DOMAIN; u.uDomI.value.set(Math.floor(fx), Math.floor(fz)); u.uDomF.value.set(fx - Math.floor(fx), fz - Math.floor(fz)); const f = (v: number, w: number) => (v / w) % (Math.PI * 2); u.uWarpPh.value.set(f(o.z, WARP[0]), f(o.z, WARP[1]), f(o.x, WARP[2]), f(o.x, WARP[3])); u.uOrgY.value = o.y; const md = (v: number) => v - Math.floor(v / 903) * 903; u.uOrgM.value.set(md(o.x), md(o.z)); /* 903 = 3*7*43: every rock scale repeats in it */ u.uFocus.value.set(x - o.x, z - o.z);
      SCALES.forEach(([s, r], i) => { const cs = Math.cos(r) / s, sn = Math.sin(r) / s, a = o.x * cs - o.z * sn, b = o.x * sn + o.z * cs; u.uOff.value[i].set(a - Math.floor(a), b - Math.floor(b)); });
      const ci = Math.floor(x / DOMAIN), cj = Math.floor(z / DOMAIN); let dirty = false, budget = 400; if (owner[0] === 1 << 30) budget = 1e9; for (let r = 0; r < 31 && budget > 0; r++) for (let j = cj - r; j <= cj + r; j++) for (let i = ci - r; i <= ci + r; i += Math.abs(j - cj) === r ? 1 : Math.max(1, 2 * r)) { const t = (i & 63) + (j & 63) * 64; if (owner[t * 2] === i && owner[t * 2 + 1] === j) continue; owner[t * 2] = i; owner[t * 2 + 1] = j; const D = domainOf(i, j, biomeAt(x, z)); DT.set([BIOME_INDEX[D.biome], D.angByte, BIOMES[D.biome].field.size, 255], t * 4); dirty = true; budget--; } if (dirty) dom.needsUpdate = true;
    },
    dispose() { [alb, nrm, noise, macro, field, dom, ...tile, ribbon].forEach((t) => t.dispose()); },
  };
}
