import { DEPTH, HEAD } from './common';
/**
 * The one pass every tier shares: edge smoothing, lens blur and glow composite, exposure, AgX, grade, vignette, grain, dither.
 * Colour maths is identical in every tier; only the inputs differ.
 */
export const FINAL = HEAD + DEPTH + /* glsl */ `
uniform sampler2D tScene, tLens, tAo, tBloom, tShafts, tDepth, tLocal; uniform float uLocal; uniform vec2 uFull, uOut; uniform float uTrim, uExposure, uBloom, uShaft, uAoAmount, uVignette, uGrain, uDither, uSharpen, uRain, uTime, uAspect, uEdge; uniform int uFrame;
uniform vec3 uShaftColor, uWhite, uShadow, uHigh, uFloor; uniform float uDim; uniform vec2 uLook; // contrast, saturation
out vec4 outColor;

vec3 scene(vec2 uv) { return safe(textureLod(tScene, uv, 0.0).rgb); }
/** Reversible curve: edges are smoothed as the eye will see them, so a bright lamp keeps a clean outline. */
vec3 fwd(vec3 c) { return c / (1.0 + luma(c) * uExposure); }
vec3 inv(vec3 c) { return c / max(1.0 - luma(c) * uExposure, 1e-4); }

vec3 antialiased(vec2 uv) {
  vec2 t = 1.0 / uFull; vec3 C = fwd(scene(uv));
#if defined(USE_FXAA) || defined(USE_SHARPEN)
  vec3 N = fwd(scene(uv + vec2(0., t.y))), S = fwd(scene(uv - vec2(0., t.y))), E = fwd(scene(uv + vec2(t.x, 0.))), W = fwd(scene(uv - vec2(t.x, 0.)));
  float c = luma(C) * uExposure, n = luma(N) * uExposure, s = luma(S) * uExposure, e = luma(E) * uExposure, w = luma(W) * uExposure; float hi = max(c, max(max(n, s), max(e, w))), lo = min(c, min(min(n, s), min(e, w))), range = hi - lo;
#ifdef USE_FXAA
  if (range > max(0.018, hi * uEdge)) {
    float ne = luma(fwd(scene(uv + t))) * uExposure, sw = luma(fwd(scene(uv - t))) * uExposure, nw = luma(fwd(scene(uv + vec2(-t.x, t.y)))) * uExposure, se = luma(fwd(scene(uv + vec2(t.x, -t.y)))) * uExposure;
    float eh = abs(nw + sw - 2.0 * w) + abs(n + s - 2.0 * c) * 2.0 + abs(ne + se - 2.0 * e), ev = abs(nw + ne - 2.0 * n) + abs(w + e - 2.0 * c) * 2.0 + abs(sw + se - 2.0 * s); bool horz = eh >= ev;
    float l1 = horz ? s : w, l2 = horz ? n : e, g1 = abs(l1 - c), g2 = abs(l2 - c); float sgn = g1 >= g2 ? -1.0 : 1.0, grad = max(g1, g2) * 0.25, avg = 0.5 * ((g1 >= g2 ? l1 : l2) + c); vec2 nrm = horz ? vec2(0., t.y) : vec2(t.x, 0.), dir = horz ? vec2(t.x, 0.) : vec2(0., t.y);
    vec2 base = uv + nrm * sgn * 0.5; float dn = 0.0, dp = 0.0, en = 0.0, ep = 0.0; bool fn = false, fp = false; float st = 1.0;
    for (int i = 0; i < 7; i++) { if (!fn) { dn += st; en = luma(fwd(scene(base - dir * dn))) * uExposure - avg; fn = abs(en) >= grad; } if (!fp) { dp += st; ep = luma(fwd(scene(base + dir * dp))) * uExposure - avg; fp = abs(ep) >= grad; } if (fn && fp) break; st = i < 2 ? 1.0 : i < 4 ? 2.0 : 4.0; }
    bool nearN = dn < dp; float dist = min(dn, dp), span = dn + dp, off = 0.5 - dist / span; bool good = ((nearN ? en : ep) < 0.0) != (c - avg < 0.0); off = good ? off : 0.0;
    float sub = clamp(abs((2.0 * (n + s + e + w) + ne + nw + se + sw) / 12.0 - c) / range, 0.0, 1.0); sub = sub * sub * (3.0 - 2.0 * sub); off = max(off, sub * sub * 0.6);
    vec3 O = sgn > 0.0 ? (horz ? N : E) : (horz ? S : W); return inv(mix(C, O, off));
  }
#endif
#ifdef USE_SHARPEN
  // Contrast-aware sharpening keeps detail when the frame is drawn below screen resolution. Never overshoots its neighbours.
  vec3 mn = min(C, min(min(N, S), min(E, W))), mx = max(C, max(max(N, S), max(E, W))); C = clamp(C + (C * 4.0 - N - S - E - W) * uSharpen, mn, mx);
#endif
#endif
  return inv(C);
}

// AgX display transform (Troy Sobotka), rec.2020 variant with the published polynomial fit.
const mat3 TO2020 = mat3(0.6274, 0.0691, 0.0164, 0.3293, 0.9195, 0.0880, 0.0433, 0.0113, 0.8956), FROM2020 = mat3(1.6605, -0.1246, -0.0182, -0.5876, 1.1329, -0.1006, -0.0728, -0.0083, 1.1187);
const mat3 INSET = mat3(0.856627153315983, 0.137318972929847, 0.11189821299995, 0.0951212405381588, 0.761241990602591, 0.0767994186031903, 0.0482516061458583, 0.101439036467562, 0.811302368396859);
const mat3 OUTSET = mat3(1.1271005818144368, -0.1413297634984383, -0.14132976349843826, -0.11060664309660323, 1.157823702216272, -0.11060664309660294, -0.016493938717834573, -0.016493938717834257, 1.2519364065950405);
vec3 agx(vec3 c) {
  c = INSET * (TO2020 * c); c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.5, 0.0, 1.0); vec3 x2 = c * c, x4 = x2 * x2;
  c = 15.5 * x4 * x2 - 40.14 * x4 * c + 31.96 * x4 - 6.868 * x2 * c + 0.4298 * x2 + 0.1191 * c - 0.00232;
  // Look, applied where film would hold it: contrast round mid grey, then saturation, then split tone.
  c = max(c, 0.0); float l = luma(c); c = pow(c, vec3(uLook.x)) * pow(0.46, 1.0 - uLook.x); c = min(c, 1.0); l = luma(c); c = max(mix(vec3(l), c, uLook.y * mix(uDim, 1.0, smoothstep(0.12, 0.5, l))), 0.0); // moonlit tones lose colour as they do to the eye, lamps keep theirs
 
  float sh = 1.0 - smoothstep(0.0, 0.5, l), hh = smoothstep(0.4, 0.95, l) * (1.0 - smoothstep(0.93, 1.0, l)); c += uShadow * sh + uHigh * hh;
  return clamp(FROM2020 * pow(max(OUTSET * c, 0.0), vec3(2.2)), 0.0, 1.0);
}
vec3 oetf(vec3 c) { return mix(1.055 * pow(max(c, 1e-7), vec3(1.0 / 2.4)) - 0.055, c * 12.92, lessThanEqual(c, vec3(0.0031308))); }

/** Beads and slow runs of water on the lens. Returns a uv offset. */
vec2 droplets(vec2 uv, out float wet) {
  vec2 off = vec2(0.0); wet = 0.0;
  for (int k = 0; k < 2; k++) { float sc = k == 0 ? 7.0 : 15.0; vec2 q = uv * vec2(uAspect, 1.0) * sc; float slide = k == 0 ? uTime * 0.05 : 0.0; q.y += slide; ivec2 id = ivec2(floor(q)); vec3 r = rand3(id, 40 + k), life = rand3(id, 90 + k); float age = fract(uTime * (0.03 + life.x * 0.05) + life.y), size = (0.08 + r.z * 0.22) * smoothstep(0.0, 0.08, age) * (1.0 - smoothstep(0.6, 1.0, age)) * step(life.z, uRain * 0.75); vec2 f = fract(q) - 0.5 - (r.xy - 0.5) * 0.5; f.y *= 0.82; float d = length(f); float m = smoothstep(size, size * 0.72, d); off -= f / max(size, 0.02) * m * 0.035; wet = max(wet, m); }
  return off;
}

void main() {
  vec2 uv = vUv; float wet = 0.0;
#ifdef USE_RAIN
  if (uRain > 0.0) uv = clamp(uv + droplets(uv, wet), 0.001, 0.999);
#endif
  vec3 col = antialiased(uv);
#ifdef USE_AO
  if (uAoAmount > 0.0) { // depth-aware upsample from half resolution
    float z = linearDepth(textureLod(tDepth, uv, 0.0).r); vec2 hs = vec2(textureSize(tAo, 0)), q = uv * hs - 0.5, f = fract(q); ivec2 b = ivec2(floor(q)), m = ivec2(hs) - 1; float s = 0.0, w = 0.0;
    for (int i = 0; i < 4; i++) { ivec2 o = ivec2(i & 1, i >> 1); vec2 a = texelFetch(tAo, clamp(b + o, ivec2(0), m), 0).rg; float k = (o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y) * (1e-3 + max(0.0, 1.0 - abs(a.g - z) * 12.0 / (0.05 + z))) + 1e-5; s += a.r * k; w += k; }
    col *= mix(1.0, s / w, uAoAmount * (1.0 - smoothstep(0.7, 2.5, luma(col) * uExposure)));
  }
#endif
#ifdef USE_LENS
  vec4 lens = vec4(0.0); vec2 lt = 0.5 / vec2(textureSize(tLens, 0)); for (int i = 0; i < 4; i++) lens += textureLod(tLens, uv + vec2((i & 1) == 0 ? -lt.x : lt.x, (i >> 1) == 0 ? -lt.y : lt.y), 0.0) * 0.25; col = mix(col, lens.rgb, lens.a);
#endif
#ifdef USE_BLOOM
  vec3 glow = textureLod(tBloom, uv, 0.0).rgb; col = mix(col, glow, uBloom);
  if (wet > 0.0) col = mix(col, glow, 0.15 * wet);
#endif
#ifdef USE_SHAFTS
  if (uShaft > 0.0) { vec2 st = 1.0 / vec2(textureSize(tShafts, 0)); float sh = 0.0; for (int i = 0; i < 4; i++) sh += textureLod(tShafts, uv + vec2((i & 1) == 0 ? -st.x : st.x, (i >> 1) == 0 ? -st.y : st.y), 0.0).r; col += uShaftColor * sh * 0.25 * uShaft; } // four soft taps: the gathering pass is dithered, and its grain must not show in dark corners
#endif
#ifdef USE_BLOOM
  // Phone cameras expose each part of the picture a little on its own: a dim coach opens up while the bright window holds.
  if (uLocal > 0.0) col *= exp2(-uLocal * clamp(log2(luma(textureLod(tLocal, uv, 0.0).rgb) * uExposure + 1e-3) + 2.1, -3.5, 3.0));
#endif
  vec2 v = (vUv - 0.5) * vec2(mix(1.0, uAspect, 0.35), 1.0); float vig = 1.0 / pow(1.0 + dot(v, v) * uVignette, 2.0);
  col = oetf(agx(col * uWhite * (uExposure * uTrim * vig)));
  col = uFloor + col * (1.0 - uFloor); // film base: the darkest tone is never empty black
  ivec2 px = ivec2(gl_FragCoord.xy);
  if (uGrain > 0.0) { float g = dot(rand3(px, uFrame) + rand3(px / 2 + 911, uFrame) * 0.5, vec3(1.0)) / 4.5 - 0.5, l = luma(col); col += g * uGrain * (0.25 + 0.75 * smoothstep(0.02, 0.35, l)) * (1.0 - 0.75 * l); }
  vec3 r0 = rand3(px, uFrame + 7001), r1 = rand3(px, uFrame + 9001); col += (r0 - r1) * uDither / 255.0; // triangular noise, one code value: no banding at night
  outColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}`;
