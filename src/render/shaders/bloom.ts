import { HEAD } from './common';
/** 13-tap downsample. FIRST adds a soft brightness weight so tiny lamps do not flicker as they move across pixels. */
export const DOWN = HEAD + /* glsl */ `
uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uExposure; out vec4 outColor;
vec3 s(float x, float y) { return safe(texture(tSrc, vUv + vec2(x, y) * uTexel).rgb); }
#ifdef FIRST
vec4 box(vec3 a, vec3 b, vec3 c, vec3 d) { vec3 m = (a + b + c + d) * 0.25; float w = 1.0 / (1.0 + luma(m) * uExposure * 0.12); return vec4(m * w, w); }
#else
vec4 box(vec3 a, vec3 b, vec3 c, vec3 d) { return vec4((a + b + c + d) * 0.25, 1.0); }
#endif
void main() {
  vec3 a = s(-2., 2.), b = s(0., 2.), c = s(2., 2.), d = s(-2., 0.), e = s(0., 0.), f = s(2., 0.), g = s(-2., -2.), h = s(0., -2.), i = s(2., -2.), j = s(-1., 1.), k = s(1., 1.), l = s(-1., -1.), m = s(1., -1.);
  vec4 r = box(j, k, l, m) * 0.5 + (box(a, b, d, e) + box(b, c, e, f) + box(d, e, g, h) + box(e, f, h, i)) * 0.125;
  outColor = vec4(r.rgb / max(r.a, 1e-4), 1.0);
}`;
/** 9-tap tent upsample, blended into the next larger level with alpha = spread. */
export const UP = HEAD + /* glsl */ `
uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uSpread; out vec4 outColor;
vec3 s(float x, float y) { return texture(tSrc, vUv + vec2(x, y) * uTexel).rgb; }
void main() { vec3 c = s(0., 0.) * 4.0 + (s(-1., 0.) + s(1., 0.) + s(0., -1.) + s(0., 1.)) * 2.0 + s(-1., -1.) + s(1., -1.) + s(-1., 1.) + s(1., 1.); outColor = vec4(c / 16.0, uSpread); }`;
