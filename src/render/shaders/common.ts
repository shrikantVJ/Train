/** GLSL shared by every pass. All passes are GLSL ES 3 and use one full-screen triangle. */
export const VERT = /* glsl */ `
in vec3 position; out vec2 vUv;
void main() { vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

export const HEAD = /* glsl */ `
precision highp float; precision highp int; precision highp sampler2D;
in vec2 vUv;
const vec3 LUMA = vec3(0.2126, 0.7152, 0.0722);
float luma(vec3 c) { return dot(c, LUMA); }
/** NaN, infinity and negative guard: one bad pixel must never spread through the blur chain. */
vec3 safe(vec3 c) { return any(isnan(c)) || any(isinf(c)) ? vec3(0.0) : clamp(c, 0.0, 30000.0); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
uint pcg(uint v) { uint s = v * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
vec3 rand3(ivec2 p, int seed) { uint a = pcg(uint(p.x) + pcg(uint(p.y) + pcg(uint(seed)))), b = pcg(a), c = pcg(b); return vec3(a, b, c) / 4294967296.0; }
`;

/** Depth helpers. uProj = (P00, P11, P20, P21), uDepth = (P22, P32, reversed ? 1 : 0, far). Works for normal and reversed depth. */
export const DEPTH = /* glsl */ `
uniform vec4 uProj, uDepth;
float linearDepth(float d) { float n = uDepth.z > 0.5 ? d : d * 2.0 - 1.0; float z = uDepth.y / (n + uDepth.x); return z > 0.0 ? min(z, uDepth.w) : uDepth.w; }
vec3 viewPos(vec2 uv, float z) { return vec3((uv * 2.0 - 1.0 + uProj.zw) / uProj.xy * z, -z); }
bool isSky(float z) { return z > uDepth.w * 0.66; }
`;
