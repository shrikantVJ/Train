import { DEPTH, HEAD } from './common';

/** 1x1 pass: smoothed focus distance, median of nine taps round the screen centre, so a window bar does not steal focus from the view. */
export const FOCUS = HEAD + DEPTH + /* glsl */ `
uniform sampler2D tDepth, tPrev; uniform float uBlend; out vec4 outColor;
void main() {
  float v[9]; for (int i = 0; i < 9; i++) { vec2 o = vec2(float(i % 3) - 1.0, float(i / 3) - 1.0) * vec2(0.045, 0.06); v[i] = 1.0 / max(0.2, linearDepth(textureLod(tDepth, vec2(0.5) + o, 0.0).r)); }
  for (int i = 0; i < 5; i++) for (int j = i + 1; j < 9; j++) if (v[j] < v[i]) { float t = v[i]; v[i] = v[j]; v[j] = t; }
  float p = texelFetch(tPrev, ivec2(0), 0).r; if (isnan(p) || isinf(p)) p = v[4]; outColor = vec4(mix(p, v[4], uBlend), 0.0, 0.0, 1.0);
}`;

/** Half-resolution set-up: colour with occlusion, signed blur radius, and velocity from depth reprojection. */
export const PREP = HEAD + DEPTH + /* glsl */ `
uniform sampler2D tScene, tDepth, tFocus, tAo; uniform vec2 uFull; uniform float uAperture, uMaxCoc, uAoAmount, uExposure;
uniform mat4 uProjMat; uniform vec3 uVelGround, uVelTrain, uTrkPos, uTrkUp, uTrkRight, uTrkFwd; uniform float uTrkCurve, uMaxVel;
layout(location = 0) out vec4 outColor; layout(location = 1) out vec4 outInfo;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy) * 2, m = ivec2(uFull) - 1; float z = linearDepth(texelFetch(tDepth, min(p, m), 0).r); vec3 c = vec3(0.0); float w = 0.0;
  for (int i = 0; i < 4; i++) { vec3 s = safe(texelFetch(tScene, min(p + ivec2(i & 1, i >> 1), m), 0).rgb); float k = 1.0 / (1.0 + luma(s) * uExposure * 0.25); c += s * k; w += k; }
  c /= w;
#ifdef USE_AO
  float ao = texture(tAo, vUv).r; c *= mix(1.0, ao, uAoAmount * (1.0 - smoothstep(0.7, 2.5, luma(c) * uExposure)));
#endif
  float invF = texelFetch(tFocus, ivec2(0), 0).r, coc = clamp((invF - 1.0 / max(z, 0.05)) * uAperture, -uMaxCoc, uMaxCoc);
  // Everything inside the vehicle gauge moves with the train, everything else stands still. Below 1.1 m the gauge narrows, so platform edges count as ground.
  vec3 P = viewPos((vec2(p) + 0.5) / uFull, z), q = P - uTrkPos; float a = dot(q, uTrkFwd), far = min(abs(a), 400.0), d = dot(q, uTrkRight) - 0.5 * uTrkCurve * far * far, h = dot(q, uTrkUp), train = abs(d) < (h < 1.1 ? 1.655 : 1.78) && h > 0.03 && h < 5.2 ? 1.0 : 0.0;
  vec2 vel = vec2(0.0); if (!isSky(z)) { vec3 D = train > 0.5 ? uVelTrain : uVelGround; vec4 A = uProjMat * vec4(P + D * 0.5, 1.0), B = uProjMat * vec4(P - D * 0.5, 1.0); if (A.w > 0.05 && B.w > 0.05) vel = (A.xy / A.w - B.xy / B.w) * 0.25 * uFull; else vel = normalize((uProjMat * vec4(D, 0.0)).xy + 1e-6) * uMaxVel; float l = length(vel); vel *= min(1.0, uMaxVel / max(l, 1e-4)); }
  outColor = vec4(c, coc); outInfo = vec4(vel, z, train);
}`;

/** One gather for both effects: shutter streak where the ground runs, round lens blur elsewhere. rgb = blurred colour, a = how much to use. */
export const GATHER = HEAD + /* glsl */ `
uniform sampler2D tColor, tInfo; uniform vec2 uTexel; uniform float uMaxCoc; out vec4 outColor;
void main() {
  vec4 c = texture(tColor, vUv), g = texture(tInfo, vUv); float n = ign(gl_FragCoord.xy), vl = length(g.xy);
  if (vl > 0.6) {
    vec3 sum = c.rgb; float w = 1.0; vec2 perp = vec2(-g.y, g.x) / vl * abs(c.a);
    for (int i = 0; i < VTAPS; i++) { float t = (float(i) + n) / float(VTAPS) - 0.5; vec2 uv = vUv + (g.xy * t + perp * (fract(n * 7.0 + float(i) * 0.618) * 2.0 - 1.0)) * uTexel; vec4 s = textureLod(tInfo, uv, 0.0); float k = abs(s.a - g.a) < 0.5 ? 1.0 : 0.0; k *= smoothstep(0.0, 1.0, length(s.xy) / vl * 2.0); sum += textureLod(tColor, uv, 0.0).rgb * k; w += k; }
    outColor = vec4(sum / w, max(smoothstep(0.35, 1.4, vl), smoothstep(0.3, 1.2, abs(c.a)))); return;
  }
#ifdef USE_DOF
  if (uMaxCoc > 0.3) {
    vec3 sum = c.rgb; float tot = 1.0, size = abs(c.a), spill = 0.0, r = 0.55, ang = n * 6.2831853;
    float grow = (uMaxCoc * uMaxCoc) / (2.0 * float(DTAPS));
    for (int i = 0; i < DTAPS; i++) { r += grow / r; ang += 2.39996323; vec2 uv = vUv + vec2(cos(ang), sin(ang)) * r * uTexel; vec4 s = textureLod(tColor, uv, 0.0); float sz = textureLod(tInfo, uv, 0.0).b, ss = abs(s.a); bool behind = sz > g.b; if (behind) ss = min(ss, size * 2.0); float m = smoothstep(r - 0.6, r + 0.6, ss); sum += mix(sum / tot, s.rgb, m); tot += 1.0; if (!behind) spill += m; }
    outColor = vec4(sum / tot, max(smoothstep(0.35, 1.3, size), smoothstep(0.05, 0.45, spill / float(DTAPS)))); return;
  }
#endif
  outColor = vec4(c.rgb, 0.0);
}`;
