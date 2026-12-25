import { DEPTH, HEAD } from './common';
/** Ground-truth ambient occlusion at half resolution. Output: r = visibility, g = linear depth (for the blur and the upsample). */
export const AO = HEAD + DEPTH + /* glsl */ `
uniform sampler2D tDepth; uniform vec2 uFull; uniform float uInside;
out vec2 outAo;
float at(ivec2 p) { return linearDepth(texelFetch(tDepth, clamp(p, ivec2(0), ivec2(uFull) - 1), 0).r); }
vec3 posAt(ivec2 p) { return viewPos((vec2(p) + 0.5) / uFull, at(p)); }
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy) * 2; float z = at(p); outAo = vec2(1.0, min(z, 60000.0));
  if (z > 160.0) return;
  vec3 P = posAt(p), l = P - posAt(p - ivec2(1, 0)), r = posAt(p + ivec2(1, 0)) - P, d = P - posAt(p - ivec2(0, 1)), u = posAt(p + ivec2(0, 1)) - P;
  // Normal from the nearer neighbour on each axis, so silhouettes keep clean normals.
  vec3 N = normalize(cross(abs(l.z) < abs(r.z) ? l : r, abs(d.z) < abs(u.z) ? d : u)), V = normalize(-P); if (dot(N, V) < 0.0) N = -N;
  P += N * z * 0.0015;
  float radius = mix(clamp(0.45 + z * 0.035, 0.45, 3.0), clamp(0.16 + z * 0.08, 0.16, 0.6), uInside), px = radius * uProj.y * 0.5 * uFull.y / z; px = min(px, uFull.y * 0.12);
  if (px < 2.0) return;
  vec2 q = floor(gl_FragCoord.xy); float n1 = ign(q), n2 = fract(ign(q + 17.31) + 0.5), vis = 0.0;
  for (int s = 0; s < SLICES; s++) {
    float phi = (float(s) + n1) * 3.14159265 / float(SLICES); vec2 dir = vec2(cos(phi), sin(phi)); vec3 D = vec3(dir, 0.0), ortho = D - dot(D, V) * V, axis = cross(D, V); vec3 pn = N - axis * dot(N, axis) / max(dot(axis, axis), 1e-5);
    float pl = length(pn), cn = clamp(dot(pn, V) / max(pl, 1e-5), -1.0, 1.0), n = sign(dot(ortho, pn)) * acos(cn); float lo0 = cos(n + 1.5707963), lo1 = cos(n - 1.5707963), h0 = lo0, h1 = lo1;
    for (int j = 0; j < STEPS; j++) {
      float t = (float(j) + n2) / float(STEPS); t = t * t; vec2 o = dir * max(1.0, t * px) ; ivec2 oi = ivec2(round(o)); if (oi == ivec2(0)) oi = ivec2(1, 0);
      vec3 a = posAt(p + oi) - P, b = posAt(p - oi) - P; float la = length(a), lb = length(b);
      h0 = max(h0, mix(lo0, dot(a / la, V), smoothstep(1.0, 0.35, la / radius))); h1 = max(h1, mix(lo1, dot(b / lb, V), smoothstep(1.0, 0.35, lb / radius)));
    }
    float a1 = -acos(clamp(h1, -1.0, 1.0)), a0 = acos(clamp(h0, -1.0, 1.0)); a1 = n + max(a1 - n, -1.5707963); a0 = n + min(a0 - n, 1.5707963);
    vis += pl * 0.25 * ((cn + 2.0 * a0 * sin(n) - cos(2.0 * a0 - n)) + (cn + 2.0 * a1 * sin(n) - cos(2.0 * a1 - n)));
  }
  vis = clamp(vis / float(SLICES), 0.0, 1.0);
  outAo.r = mix(vis, 1.0, smoothstep(50.0, 160.0, z));
}`;

/** 4x4 depth-aware box: exactly removes the interleaved gradient noise pattern. */
export const AO_BLUR = HEAD + /* glsl */ `
uniform sampler2D tAo; out vec2 outAo;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy), m = textureSize(tAo, 0) - 1; vec2 c = texelFetch(tAo, p, 0).rg; float sum = c.r, w = 1.0, k = 14.0 / (0.05 + c.g);
  for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { if (x == 0 && y == 0) continue; vec2 s = texelFetch(tAo, clamp(p + ivec2(x, y), ivec2(0), m), 0).rg; float g = max(0.0, 1.0 - abs(s.g - c.g) * k) * ((abs(x) == 2 ? 0.5 : 1.0) * (abs(y) == 2 ? 0.5 : 1.0)); sum += s.r * g; w += g; }
  outAo = vec2(sum / w, c.g);
}`;
