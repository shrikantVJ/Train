import type { Quality, Tier } from './contracts';

const T: Record<Tier, Quality> = {
  low: { tier: 'low', pixelRatio: 1, shadows: false, shadowMapSize: 1024, shadowCascades: 1, terrainRange: 1800, terrainRes: 40, textureMax: 512, anisotropy: 2, treeDensity: 0.35, grassDensity: 0.2, grassRange: 40, lod0Range: 14, lod1Range: 60, maxTris: 180_000, post: { bloom: true, ao: false, dof: false, motionBlur: false, aa: 'none', grain: false, ssr: false } },
  medium: { tier: 'medium', pixelRatio: 1.35, shadows: true, shadowMapSize: 1024, shadowCascades: 1, terrainRange: 3000, terrainRes: 56, textureMax: 1024, anisotropy: 4, treeDensity: 0.6, grassDensity: 0.5, grassRange: 70, lod0Range: 24, lod1Range: 110, maxTris: 600_000, post: { bloom: true, ao: false, dof: false, motionBlur: false, aa: 'fxaa', grain: true, ssr: false } },
  high: { tier: 'high', pixelRatio: 1.75, shadows: true, shadowMapSize: 2048, shadowCascades: 2, terrainRange: 5000, terrainRes: 80, textureMax: 2048, anisotropy: 8, treeDensity: 0.85, grassDensity: 0.8, grassRange: 110, lod0Range: 40, lod1Range: 180, maxTris: 1_100_000, post: { bloom: true, ao: true, dof: true, motionBlur: true, aa: 'smaa', grain: true, ssr: false } },
  ultra: { tier: 'ultra', pixelRatio: 2, shadows: true, shadowMapSize: 2048, shadowCascades: 3, terrainRange: 8000, terrainRes: 112, textureMax: 2048, anisotropy: 16, treeDensity: 1, grassDensity: 1, grassRange: 160, lod0Range: 70, lod1Range: 280, maxTris: 2_500_000, post: { bloom: true, ao: true, dof: true, motionBlur: true, aa: 'smaa', grain: true, ssr: true } },
};
export const qualityFor = (t: Tier): Quality => structuredClone(T[t]);

/** First guess from the device; the governor corrects it from measured frame time. */
export function detectTier(gl: WebGL2RenderingContext): Tier {
  const forced = new URLSearchParams(location.search).get('q') as Tier | null; if (forced && forced in T) return forced;
  const ext = gl.getExtension('WEBGL_debug_renderer_info'); const gpu = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)).toLowerCase() : '';
  const mem = (navigator as { deviceMemory?: number }).deviceMemory ?? 4; const mobile = /android|iphone|ipad|mobile/i.test(navigator.userAgent);
  if (/swiftshader|llvmpipe/.test(gpu)) return 'low';
  if (mobile) { if (/adreno \(tm\) (7[3-9]|8)\d|mali-g7(1[05]|2)|immortalis|apple gpu/.test(gpu)) return 'high'; if (mem <= 3 || /adreno \(tm\) [345]\d\d|mali-(t|g5[0-2])|powervr/.test(gpu)) return 'low'; return 'medium'; }
  return /rtx|radeon rx|apple m\d/.test(gpu) ? 'ultra' : mem >= 8 ? 'high' : 'medium';
}
