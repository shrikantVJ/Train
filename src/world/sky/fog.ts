import * as THREE from 'three';
import { LAMP_GLSL, LAMP_LIGHT, LAMP_VECS } from './lampLight';
/**
 * Aerial perspective for every material. Replaces three's fog chunks: height-aware haze whose colour is the sky at the horizon in
 * that direction, applied in linear light before tone mapping. The dome uses the same functions, so land melts into the sky with no seam.
 * All parameters live in one shared Float32Array: eight vec4, passed by reference into every material that uses three's fog uniforms.
 *   0 rgb base horizon, w density per metre at the reference height     1 rgb wide sun lobe, w 1/scale height
 *   2 rgb tight sun lobe, w reference height (scene y)                  3 rgb moon lobe, w inverse visibility cap
 *   4 sun azimuth xz, moon azimuth xz                                  5 rgb extinction tint, w dome ground height
 *   6 rgb colour higher up, w ground mist density per metre, lying within a few metres of the rails' level
 *   7 cloud shadows on far land: xz offset in turns of 3.6 km, z how dark (0 off), w how much of the land is shaded
 *   8 to 21 lamps beside the line, see lampLight.ts
 */
export const ATMO = new Float32Array(LAMP_VECS * 4);
const FN = /* glsl */`
#define K_FOG_PARS
uniform vec4 uAtmo[${LAMP_VECS}];
vec3 kHorizon( vec3 d ) {
  vec2 a = d.xz * inversesqrt( dot( d.xz, d.xz ) + 1e-6 );
  float s = 0.5 + 0.5 * dot( a, uAtmo[4].xy ), m = 0.5 + 0.5 * dot( a, uAtmo[4].zw ); s *= s; m *= m; float s4 = s * s; s4 *= s4; s4 *= s4;
  return mix( uAtmo[0].rgb + uAtmo[1].rgb * s + uAtmo[2].rgb * s4 + uAtmo[3].rgb * m * m, uAtmo[6].rgb, clamp( d.y * 2.2, 0.0, 0.75 ) );
}
/* optical depth of the haze layer from camera height y along a ray that climbs dy over length l */
float kLayer( float n, float k, float h, float dy, float l ) { float q = dy * k; return n * exp( -max( -0.5, h * k ) ) * l * ( abs( q ) < 1e-3 ? 1.0 - 0.5 * q : ( 1.0 - exp( -clamp( q, -8.0, 40.0 ) ) ) / q ); }
float kHaze( float y, float dy, float l ) { float h = y - uAtmo[2].w; return kLayer( uAtmo[0].w, uAtmo[1].w, h, dy, l ) + ( uAtmo[6].w > 0.0 ? min( kLayer( uAtmo[6].w, 0.14, h, dy, l ), mix( 9.0, 0.3, smoothstep( 12.0, 60.0, - h - dy ) ) ) : 0.0 ); }
/* soft patches of cloud shade that slide over far fields; the ground near the camera stays sunlit */
float kCloudShade( vec3 ray ) {
  if ( uAtmo[7].z <= 0.0 ) return 1.0; vec2 q = ( ( ray + cameraPosition ).xz / 3600.0 + uAtmo[7].xy ) * 6.2831853; float l = dot( ray.xz, ray.xz );
  float f = sin( 2.0 * q.x + 1.4 * sin( q.y ) ) * sin( 3.0 * q.y + 1.7 * sin( 2.0 * q.x ) ) + 0.34 * sin( 7.0 * q.x + 4.0 * q.y ) + 0.2 * sin( 9.0 * q.y - 11.0 * q.x );
  return 1.0 - uAtmo[7].z * smoothstep( uAtmo[7].w, uAtmo[7].w + 0.28, f ) * smoothstep( 2.0e4, 3.0e5, l );
}
vec3 kApplyFog( vec3 c, vec3 ray ) { float l = length( ray ); vec3 t = exp( -kHaze( cameraPosition.y, ray.y, l ) * uAtmo[5].rgb ); return c * t + kHorizon( ray / max( l, 1e-4 ) ) * ( 1.0 - t ); }
`;
export const FOG_GLSL = FN;
let done = false;
export function installFog(): void {
  if (done) return; done = true; const C = THREE.ShaderChunk as unknown as Record<string, string>, orig = C.fog_fragment.replace('#ifdef USE_FOG', '').replace(/#endif\s*$/, '');
  C.fog_pars_vertex = '#ifdef USE_FOG\n varying float vFogDepth; varying vec3 vKRay;\n#endif'; C.fog_vertex = '#ifdef USE_FOG\n vFogDepth = - mvPosition.z; vKRay = ( vec4( mvPosition.xyz, 0.0 ) * viewMatrix ).xyz;\n#endif';
  C.fog_pars_fragment = C.fog_pars_fragment.replace('varying float vFogDepth;', `varying float vFogDepth; varying vec3 vKRay;\n${FN}`);
  // A lit coach seen from the dark outside: the train's materials name their own lamp level uBakeLamp. Night exposure would burn those rooms to flat white, so they are held to a warm glow you can see into.
  C.opaque_fragment += `\n#ifdef uBakeLamp\n { vec3 kI = gl_FragColor.rgb; float kY = dot( kI, vec3( 0.2126, 0.7152, 0.0722 ) ), kT = smoothstep( 0.14, 0.5, kY ) * clamp( uBakeLamp.g * 1.6, 0.0, 1.0 ); gl_FragColor.rgb = mix( kI, mix( kI, vec3( kY ), 0.6 ) * vec3( 1.3, 0.93, 0.5 ), kT ) / ( 1.0 + 3.6 * kT * kY ); }\n#endif\n`;
  C.opaque_fragment += '\n#if defined( USE_FOG ) && defined( K_FOG_PARS )\n if ( uAtmo[1].w > 0.0 ) gl_FragColor.rgb = kApplyFog( gl_FragColor.rgb, vKRay );\n #define K_FOGGED\n#endif\n';
  C.lights_fragment_begin = C.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n#if defined( USE_FOG ) && defined( K_FOG_PARS )\n directLight.color *= kCloudShade( vKRay );\n#endif');
  /* the head lamp is a thousand times brighter than the rest of the night: its near ground is held inside what a screen can show, its far reach stays */
  C.lights_fragment_begin = C.lights_fragment_begin.replace('getSpotLightInfo( spotLight, geometryPosition, directLight );', 'getSpotLightInfo( spotLight, geometryPosition, directLight );\n\t\tdirectLight.color *= 0.55 / ( 1.0 + 0.5 * dot( directLight.color, vec3( 0.333 ) ) );');
  C.lights_fragment_end = `${LAMP_LIGHT}\n${C.lights_fragment_end}`; C.lights_pars_begin += LAMP_GLSL;
  // Hand-written shaders that only include <fog_fragment> are fogged here; ones that never got the shared table fall back to plain fog.
  C.fog_fragment = `#if defined( USE_FOG ) && ! defined( K_FOGGED )\n if ( uAtmo[1].w > 0.0 ) gl_FragColor.rgb = kApplyFog( gl_FragColor.rgb, vKRay ); else {\n${orig}\n}\n#endif`;
  const add = (u?: Record<string, THREE.IUniform>) => { if (u && 'fogColor' in u) u.uAtmo = { value: ATMO }; };
  add(THREE.UniformsLib.fog as never); for (const s of Object.values(THREE.ShaderLib)) add(s.uniforms);
}
installFog();
