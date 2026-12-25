import { DEPTH, HEAD } from './common';
/** Light shafts. Pass 1 gathers the visible bright sky toward the light, pass 2 repeats with a finer stride: 64 effective samples for 16 taps. */
export const SHAFTS_A = HEAD + DEPTH + /* glsl */ `
uniform sampler2D tDepth, tBright; uniform vec3 uLight; uniform float uAspect, uExposure, uFrame; out vec4 outColor;
void main() {
  vec2 d = (uLight.xy - vUv) * 0.94; float len = length(d * vec2(uAspect, 1.0)); d *= min(1.0, 0.75 / max(len, 1e-3)); float j = ign(gl_FragCoord.xy), sum = 0.0, w = 0.0;
  for (int i = 0; i < 8; i++) { float t = (float(i) + j) / 8.0; vec2 q = vUv + d * t; float in_ = step(0.0, q.x) * step(q.x, 1.0) * step(0.0, q.y) * step(q.y, 1.0);
    float sky = isSky(linearDepth(textureLod(tDepth, clamp(q, 0.001, 0.999), 0.0).r)) ? 1.0 : 0.0, near = exp(-3.2 * length((q - uLight.xy) * vec2(uAspect, 1.0))), b = luma(texture(tBright, clamp(q, 0.0, 1.0)).rgb) * uExposure;
    float k = exp(-1.6 * t); sum += sky * near * (0.35 + 0.65 * min(b, 3.0)) * k * in_; w += k; }
  outColor = vec4(vec3(sum / w), 1.0);
}`;
export const SHAFTS_B = HEAD + /* glsl */ `
uniform sampler2D tSrc; uniform vec3 uLight; uniform float uAspect; out vec4 outColor;
void main() {
  vec2 d = (uLight.xy - vUv) * 0.94 / 8.0; float len = length(d * vec2(uAspect, 1.0)); d *= min(1.0, 0.1 / max(len, 1e-4)); float j = ign(gl_FragCoord.xy + 5.7), sum = 0.0;
  for (int i = 0; i < 8; i++) sum += texture(tSrc, vUv + d * ((float(i) + j) / 8.0)).r; outColor = vec4(vec3(sum / 8.0), 1.0);
}`;
