import * as THREE from 'three';
/**
 * Aerial perspective for every material. Replaces three's fog chunks: height-aware haze whose colour is the sky at the horizon in
 * that direction, applied in linear light before tone mapping. The dome uses the same functions, so land melts into the sky with no seam.
 * All parameters live in one shared Float32Array: seven vec4, passed by reference into every material that uses three's fog uniforms.
 *   0 rgb base horizon, w density per metre at the reference height     1 rgb wide sun lobe, w 1/scale height
 *   2 rgb tight sun lobe, w reference height (scene y)                  3 rgb moon lobe, w inverse visibility cap
 *   4 sun azimuth xz, moon azimuth xz                                  5 rgb extinction tint, w dome ground height
 *   6 rgb colour higher up, w unused
 */
export const ATMO = new Float32Array(28);
const FN = /* glsl */`
#define K_FOG_PARS
uniform vec4 uAtmo[7];
vec3 kHorizon( vec3 d ) {
  vec2 a = d.xz * inversesqrt( dot( d.xz, d.xz ) + 1e-6 );
  float s = 0.5 + 0.5 * dot( a, uAtmo[4].xy ), m = 0.5 + 0.5 * dot( a, uAtmo[4].zw ); s *= s; m *= m; float s4 = s * s; s4 *= s4; s4 *= s4;
  return mix( uAtmo[0].rgb + uAtmo[1].rgb * s + uAtmo[2].rgb * s4 + uAtmo[3].rgb * m * m, uAtmo[6].rgb, clamp( d.y * 2.2, 0.0, 0.75 ) );
}
/* optical depth of the haze layer from camera height y along a ray that climbs dy over length l */
float kHaze( float y, float dy, float l ) { float k = uAtmo[1].w, q = dy * k; return uAtmo[0].w * exp( -max( -0.5, ( y - uAtmo[2].w ) * k ) ) * l * ( abs( q ) < 1e-3 ? 1.0 - 0.5 * q : ( 1.0 - exp( -clamp( q, -8.0, 40.0 ) ) ) / q ); }
vec3 kApplyFog( vec3 c, vec3 ray ) { float l = length( ray ); vec3 t = exp( -kHaze( cameraPosition.y, ray.y, l ) * uAtmo[5].rgb ); return c * t + kHorizon( ray / max( l, 1e-4 ) ) * ( 1.0 - t ); }
`;
export const FOG_GLSL = FN;
let done = false;
export function installFog(): void {
  if (done) return; done = true; const C = THREE.ShaderChunk as unknown as Record<string, string>, orig = C.fog_fragment.replace('#ifdef USE_FOG', '').replace(/#endif\s*$/, '');
  C.fog_pars_vertex = '#ifdef USE_FOG\n varying float vFogDepth; varying vec3 vKRay;\n#endif'; C.fog_vertex = '#ifdef USE_FOG\n vFogDepth = - mvPosition.z; vKRay = ( vec4( mvPosition.xyz, 0.0 ) * viewMatrix ).xyz;\n#endif';
  C.fog_pars_fragment = C.fog_pars_fragment.replace('varying float vFogDepth;', `varying float vFogDepth; varying vec3 vKRay;\n${FN}`);
  C.opaque_fragment += '\n#if defined( USE_FOG ) && defined( K_FOG_PARS )\n if ( uAtmo[1].w > 0.0 ) gl_FragColor.rgb = kApplyFog( gl_FragColor.rgb, vKRay );\n #define K_FOGGED\n#endif\n';
  // Hand-written shaders that only include <fog_fragment> are fogged here; ones that never got the shared table fall back to plain fog.
  C.fog_fragment = `#if defined( USE_FOG ) && ! defined( K_FOGGED )\n if ( uAtmo[1].w > 0.0 ) gl_FragColor.rgb = kApplyFog( gl_FragColor.rgb, vKRay ); else {\n${orig}\n}\n#endif`;
  const add = (u?: Record<string, THREE.IUniform>) => { if (u && 'fogColor' in u) u.uAtmo = { value: ATMO }; };
  add(THREE.UniformsLib.fog as never); for (const s of Object.values(THREE.ShaderLib)) add(s.uniforms);
}
installFog();
