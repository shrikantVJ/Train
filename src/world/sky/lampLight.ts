import type { TrackFrame } from '../../core/contracts';
/**
 * Lamps that stand in rows beside the line, and the glow of our own windows, added to every lit material at every tier. No light objects and no shadow maps: a row is a
 * formula (nearest two lamps of an even row that follows the curve of the track), so coaches, people, ballast, bushes and masts all get real falloff and uneven pools for the
 * price of one light. Surfaces with their own baked lamp light opt out with `#define K_NO_ROWS`.
 *
 * Shares the vec4 table of fog.ts. x is metres along the track from the camera's place on it, y metres to the right of the track, heights above the rail.
 *    8 frame origin (scene), w curvature          9 tangent x z, our train from x to x             10 window light rgb, w 1 while any row is on
 *   11 + 2i row i: y, height, pitch, x of a lamp 12 + 2i row i: rgb intensity, w number of that lamp             19 row 0 and 1 span, 20 row 2 and 3 span (from > to: everywhere but there)
 *   21 platform from x to x, z 1 when our train stands between, w free
 */
export const LAMP_VECS = 22, ROWS = 4;
export const LAMP_GLSL = /* glsl */ `
#if defined( USE_FOG ) && ! defined( K_ROW_PARS ) && ! defined( K_NO_ROWS )
#define K_ROW_PARS
float kSeed( float k, float s ) { return fract( sin( k * 12.9898 + s * 78.233 ) * 43758.547 ); }
/* light arriving at world point P with normal N; D is the mean direction it comes from */
vec3 kRowLight( vec3 P, vec3 N, out vec3 D ) {
  vec3 E = vec3( 0.0 ), q = P - uAtmo[8].xyz; D = vec3( 0.0, 1e-4, 0.0 ); vec2 T = uAtmo[9].xy; float x = dot( q.xz, T ), y = dot( q.xz, vec2( -T.y, T.x ) ) - 0.5 * uAtmo[8].w * x * x; vec3 n = vec3( dot( N.xz, T ), N.y, dot( N.xz, vec2( -T.y, T.x ) ) );
  if ( uAtmo[10].w > 0.0 && abs( y ) < 60.0 && x > uAtmo[21].x - 40.0 && x < uAtmo[21].y + 40.0 ) for ( int i = 0; i < ${ROWS}; i++ ) {
    vec4 c = uAtmo[12 + 2 * i]; if ( c.r + c.g + c.b <= 0.0 ) continue; vec4 r = uAtmo[11 + 2 * i]; float dy = r.x - y, dh = r.y - q.y; if ( abs( dy ) > 34.0 ) continue; vec4 sp = uAtmo[19 + i / 2]; vec2 span = i - ( i / 2 ) * 2 == 0 ? sp.xy : sp.zw;
    float shade = 1.0; if ( uAtmo[21].z > 0.5 && r.x * y < 0.0 && abs( y ) > 1.4 && x > uAtmo[9].z && x < uAtmo[9].w ) { float h = q.y + dh * abs( y ) / ( abs( y ) + abs( r.x ) ); shade = smoothstep( 3.7, 4.5, h ) + 0.10 * smoothstep( 1.3, 0.4, h ); }
    if ( shade <= 0.0 ) continue; float k = floor( ( x - r.w ) / r.z );
    for ( int j = 0; j < 2; j++ ) { float xk = r.w + ( k + float( j ) ) * r.z; if ( xk < uAtmo[21].x || xk > uAtmo[21].y || ( span.x < span.y ? ( xk < span.x || xk > span.y ) : ( xk > span.y && xk < span.x ) ) ) continue;
      float u = kSeed( mod( c.w + k + float( j ), 251.0 ), float( i ) ); vec3 L = vec3( xk - x, dh, dy ); float d2 = dot( L, L ), inv = inversesqrt( d2 ); L *= inv; float w = shade * ( 0.16 + 0.84 * smoothstep( -0.05, 0.45, L.y ) ) * ( u < 0.16 ? 0.12 : 0.6 + 0.7 * u ) / ( d2 + 0.8 ) * ( 1.0 - smoothstep( 500.0, 1100.0, d2 ) );
      E += c.rgb * w * max( dot( n, L ) * 0.86 + 0.14, 0.0 ); D += L * w * c.g; } }
  /* our own windows: a long strip of light at each side, broken by the panels between the windows, that lies on the ballast, the bushes and the train alongside */
  vec3 W = uAtmo[10].rgb; float a = abs( y ); if ( W.r > 0.001 && a > 1.72 && a < 16.0 && x > uAtmo[9].z && x < uAtmo[9].w ) { float s = y > 0.0 ? 1.0 : -1.0, dl = a - 1.6; vec2 L = vec2( 2.42 - q.y, -s * dl ); float d = length( L ); L /= d; float bay = abs( fract( ( x - uAtmo[9].w ) / 1.8 ) - 0.5 ) * 2.0, near = 1.0 / ( 1.0 + dl * 0.55 ), pat = mix( 1.0, 1.55 * smoothstep( 0.62 + 0.3 * ( 1.0 - near ), 0.38 - 0.3 * ( 1.0 - near ), bay ), near );
    float sill = smoothstep( -1.02, -0.25, ( q.y - 2.08 ) / max( dl, 0.05 ) + 0.15 ), w = pat * sill / ( 0.35 + d * ( 0.75 + 0.16 * d ) ) * smoothstep( 16.0, 9.0, a ) * smoothstep( 0.0, 1.2, min( x - uAtmo[9].z, uAtmo[9].w - x ) ); E += W * w * max( n.y * L.x + n.z * L.y, 0.0 ); D += vec3( 0.0, L ) * w * W.g; }
  D = normalize( D ); D = vec3( D.x * T.x - D.z * T.y, D.y, D.x * T.y + D.z * T.x ); return E; }
#endif
`;
/** Goes in front of <lights_fragment_end>. */
export const LAMP_LIGHT = /* glsl */ `
#if defined( USE_FOG ) && defined( K_ROW_PARS ) && defined( RE_Direct ) && ! defined( K_NO_ROWS )
  if ( uAtmo[10].w + uAtmo[10].r > 0.001 ) { vec3 kD, kN = inverseTransformDirection( normal, viewMatrix ), kE = kRowLight( cameraPosition + vKRay, kN, kD );
    if ( kE.r + kE.g + kE.b > 0.0004 ) {
#ifdef STANDARD
      reflectedLight.directDiffuse += kE * diffuseColor.rgb * ( 1.0 - metalnessFactor ); vec3 kL = normalize( ( viewMatrix * vec4( kD, 0.0 ) ).xyz ); float kC = dot( normal, kL );
      if ( kC > 0.02 ) reflectedLight.directSpecular += min( kE * 2.6 * BRDF_GGX( kL, geometryViewDir, geometryNormal, material ), kE * 3.0 );
#else
      reflectedLight.directDiffuse += kE * diffuseColor.rgb;
#endif
    } }
#endif`;

/** One row in track coordinates. `s0` is where any one of its lamps stands. */
export interface LampRow { d: number; h: number; pitch: number; s0: number; from: number; to: number; /** lamps stand everywhere on the platform except between from and to */ outside?: boolean; r: number; g: number; b: number }
/** What the station says about its lamps, in chainage. The sky turns it into the shader's table once a frame. */
export const LAMPS = { on: 0, s0: 0, s1: 0, rows: [] as LampRow[] };
const F = {} as TrackFrame;
export interface TrainGlow { tail: number; head: number; r: number; g: number; b: number }
/** level: how bright lamps burn now, 0..1. rowMax: phones at the lowest tier draw fewer rows. */
export function writeLamps(A: Float32Array, frameAt: (s: number, o: TrackFrame) => TrackFrame, s: number, origin: { x: number; y: number; z: number }, train: TrainGlow, level: number, rowMax: number): void {
  const f = frameAt(s, F), o = 32, on = level > 0.01 && LAMPS.on > 0 && s > LAMPS.s0 - 900 && s < LAMPS.s1 + 900; A[o] = f.x - origin.x; A[o + 1] = f.y - origin.y; A[o + 2] = f.z - origin.z; A[o + 3] = f.curvature; A[o + 4] = f.tx; A[o + 5] = f.tz; A[o + 6] = train.tail - s; A[o + 7] = train.head - s; A[o + 8] = train.r; A[o + 9] = train.g; A[o + 10] = train.b; A[o + 11] = on ? 1 : 0;
  A[84] = LAMPS.s0 - s; A[85] = LAMPS.s1 - s; A[86] = train.head > LAMPS.s0 && train.tail < LAMPS.s1 ? 1 : 0;
  for (let i = 0; i < ROWS; i++) { const r = on && i < rowMax ? LAMPS.rows[i] : undefined, q = 44 + i * 8, w = 76 + i * 2; if (!r) { A[q + 4] = A[q + 5] = A[q + 6] = 0; continue; } const k = Math.ceil((s - r.s0) / r.pitch), e = LAMPS.on * level; A[q] = r.d; A[q + 1] = r.h; A[q + 2] = r.pitch; A[q + 3] = r.s0 + k * r.pitch - s; A[q + 4] = r.r * e; A[q + 5] = r.g * e; A[q + 6] = r.b * e; A[q + 7] = ((k % 251) + 251) % 251; A[w] = (r.outside ? r.to : r.from) - s; A[w + 1] = (r.outside ? r.from : r.to) - s; }
}
