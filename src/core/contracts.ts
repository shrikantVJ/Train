/**
 * Khidki shared contracts. Owner: lead. Every module talks through these types only.
 *
 * UNITS metres, seconds, radians. Three.js right-handed, Y up. World axes: +X east, -Z north.
 * VEHICLES (glTF): front +X, up +Y, vehicle's LEFT side (looking forward) is -Z, right side is +Z.
 *   In Blender: front +X, up +Z, left +Y. Origin: centre of vehicle length, track centreline, TOP OF RAIL = 0.
 * ROUTE COORDINATES: s = chainage in metres from origin station along our track centreline;
 *   d = lateral offset in metres, POSITIVE TO THE RIGHT of travel. India runs on the left: the opposite line is at d = +5.3.
 * FLOATING ORIGIN: track/world positions are JS doubles ("world"). Scene position = world - ctx.origin.
 *   Put chunk content in a Group, store its world position in group.userData.world = {x,y,z}; the engine re-bases it.
 * LIGHT UNITS: noon sun directional intensity 5, sky ambient about 1, full moon 0.12, a well-lit night interior surface about 0.9.
 *   Exposure is owned by the sky system (noon about 0.6, dusk 1.0, night 1.6). Tone mapping happens in post (AgX/ACES).
 */
import type * as THREE from 'three';

export type Tier = 'low' | 'medium' | 'high' | 'ultra';

export interface Quality {
  tier: Tier; pixelRatio: number; shadows: boolean; shadowMapSize: number; shadowCascades: 1 | 2 | 3;
  terrainRange: number; terrainRes: number; textureMax: number; anisotropy: number;
  treeDensity: number; grassDensity: number; grassRange: number; lod0Range: number; lod1Range: number; maxTris: number;
  post: { bloom: boolean; ao: boolean; dof: boolean; motionBlur: boolean; aa: 'none' | 'fxaa' | 'smaa'; grain: boolean; ssr: boolean };
}

// ---------- data ----------
export interface LatLon { lat: number; lon: number }
export interface Station extends LatLon { code: string; name: string; state?: string; zone?: string; elev?: number }
/** Minutes are from 00:00 IST of the run's start date; day 2 03:00 = 1620. null at the ends. */
export interface Stop extends Station { km: number; arr: number | null; dep: number | null; platform?: string; approx?: boolean }
export interface TrainSummary { no: string; name: string; from: string; to: string; type: TrainType; depMin: number; durMin: number; km: number; days: number /* bitmask, bit0 = Sunday */ }
export type TrainType = 'vandebharat' | 'rajdhani' | 'shatabdi' | 'duronto' | 'tejas' | 'garibrath' | 'superfast' | 'express' | 'passenger' | 'suburban' | 'special';

export type CoachKind = 'loco' | 'eog' | 'general' | 'sleeper' | 'ac3' | 'ac2' | 'ac1' | 'chair' | 'pantry' | 'emu';
export interface Coach { label: string; kind: CoachKind; asset: string; interior?: string }
export interface Consist { coaches: Coach[]; livery: string; source: string; approx: boolean; vmaxKmh: number }

export type BiomeId = 'tn_dry_plain' | 'tn_delta_paddy' | 'tn_coast_plain' | 'palar_lakes' | 'seshachalam' | 'rayalaseema' | 'black_cotton'
  | 'raichur_boulder' | 'deccan_limestone' | 'deccan_plateau' | 'bhima_sugarcane' | 'urban' | 'ghats' | 'konkan' | 'mumbai_urban'
  | 'gangetic' | 'thar' | 'malwa' | 'himalaya_foot' | 'assam' | 'odisha_coast' | 'kerala';

export type FeatureType = 'river' | 'lake' | 'bridge' | 'tunnel' | 'cutting' | 'embankment' | 'hill' | 'town' | 'landmark' | 'levelcrossing' | 'junction' | 'road';
/** Things along the line. s0/s1 metres. side: -1 left, 1 right, 0 both or across. */
export interface RouteFeature { type: FeatureType; s0: number; s1: number; side: -1 | 0 | 1; name?: string; asset?: string; d?: number; params?: Record<string, number | string>; approx: boolean; source?: string }
export interface BiomeSpan { s0: number; s1: number; id: BiomeId }
export interface StationLayout {
  code: string; platforms: number; /** our platform is on this side */ ourSide: -1 | 1; platformLen: number; island: boolean;
  roof: 'peb' | 'shelters' | 'heritage' | 'terminal'; fob: number; elev?: number; building?: string; tier: 1 | 2 | 3;
  names: { en: string; hi?: string; local?: string; localLang?: 'ta' | 'te' | 'kn' | 'mr' | 'ml' | 'gu' | 'bn' | 'or' | 'pa' | 'ur' }; notes?: string; approx: boolean; source?: string;
}
export interface RouteData {
  trainNo: string; name: string; stops: Stop[];
  /** centreline samples, evenly spaced every `step` metres: [lat, lon, railElevationMetres] flattened */
  step: number; points: Float64Array | number[];
  biomes: BiomeSpan[]; features: RouteFeature[]; stations: Record<string, StationLayout>; consist: Consist;
  /** every station passed, halts or not, for name boards that flash by */
  passing: { code: string; name: string; s: number }[]; approxGeometry: boolean; sources: string[];
}
export interface DataStore {
  trains(): Promise<TrainSummary[]>;
  /** stop list with km and coordinates, light; used by the map */
  stops(no: string): Promise<Stop[]>;
  route(no: string): Promise<RouteData>;
  /** estimated positions of all running trains at a time; reuses the output array */
  positions(nowMs: number, out?: Float32Array): { count: number; data: Float32Array /* trainIndex, lon, lat, headingRad per train */ };
}

// ---------- track ----------
export interface TrackFrame { s: number; x: number; y: number; z: number; tx: number; tz: number; rx: number; rz: number; grade: number; curvature: number; heading: number /* rad clockwise from north */ }
export interface RouteTrack {
  readonly length: number;
  frameAt(s: number, out?: TrackFrame): TrackFrame;
  /** world position of route coords; h is height above rail top */
  at(s: number, d: number, h: number, out: { x: number; y: number; z: number }): { x: number; y: number; z: number };
  /** nearest chainage and signed lateral offset to a world point, searched near hintS */
  nearest(x: number, z: number, hintS: number, range?: number): { s: number; d: number };
  latLonAt(s: number): LatLon;
  biomeAt(s: number): { a: BiomeId; b: BiomeId; mix: number };
}

// ---------- live position ----------
export type PositionSource = 'gps' | 'user' | 'reported' | 'timetable';
export interface TrainState {
  no: string; runDate: string; s: number; speed: number /* m/s */; accel: number; status: 'scheduled' | 'running' | 'halted' | 'arrived';
  delayMin: number; source: PositionSource; asOfMs: number; prev: number; next: number /* stop indexes */; etaNextMs: number; doorsOpen: boolean;
}
export interface PositionProvider { readonly id: string; readonly label: string; available(): boolean; /** delay or fix; null when it has nothing */ fetch(no: string, runDate: string, nowMs: number): Promise<LiveFix | null> }
export interface LiveFix { source: PositionSource; asOfMs: number; s?: number; delayMin?: number; speed?: number; note?: string }

// ---------- runtime ----------
export interface EnvState {
  timeMs: number; lat: number; lon: number; hourLocal: number;
  sunDir: THREE.Vector3; sunColor: THREE.Color; sunIntensity: number; moonDir: THREE.Vector3; moonIntensity: number; moonPhase: number;
  /** 0 full day, 1 full night */ night: number; /** lamps on 0..1 */ lamps: number;
  zenith: THREE.Color; horizon: THREE.Color; ambient: THREE.Color; fogColor: THREE.Color; fogDensity: number; exposure: number;
  cloud: number; haze: number; rain: number; wet: number; wind: THREE.Vector2; envMap: THREE.Texture | null; inTunnel: number;
}
export type CameraMode = 'seat' | 'door' | 'cab' | 'chase' | 'drone' | 'trackside' | 'platform' | 'orbit';
export interface PoseTarget { getCoachFrame(index: number, out: THREE.Matrix4): THREE.Matrix4 /* scene space */; coachCount: number }

export interface AssetHandle { id: string; lods: THREE.Object3D[]; tris: number[]; bbox: THREE.Box3 }
export interface AssetLibrary {
  has(id: string): boolean;
  /** resolves with the best LODs loaded so far; geometry and materials are shared, never mutate them */
  load(id: string, maxLod?: number): Promise<AssetHandle>;
  /** named child of a kit file, with its own LODs */
  part(id: string, node: string): Promise<AssetHandle>;
  texture(id: string, opts?: { srgb?: boolean; repeat?: boolean; /** plain pixels to copy from; not meant to be drawn */ read?: boolean }): Promise<THREE.Texture>;
  json<T>(id: string): Promise<T>;
}
export interface Uniforms { uTime: { value: number }; uWind: { value: THREE.Vector2 }; uNight: { value: number }; uLamp: { value: number }; uSkyTint: { value: THREE.Color }; uSunDir: { value: THREE.Vector3 }; uWet: { value: number } }

export interface Ctx {
  renderer: THREE.WebGLRenderer; scene: THREE.Scene; camera: THREE.PerspectiveCamera; origin: { x: number; y: number; z: number };
  quality: Quality; env: EnvState; assets: AssetLibrary; uniforms: Uniforms; bus: Bus;
  route: RouteData; track: RouteTrack; train: TrainState; /** smoothed, frame-rate position used by visuals */ visualS: number; speed: number;
  pose: PoseTarget; cameraMode: CameraMode; cameraInside: boolean; terrain: TerrainQuery; dt: number; time: number;
}
export interface TerrainQuery { heightAt(x: number, z: number, hintS: number): number /* world y */ }
export interface System {
  readonly name: string;
  init(ctx: Ctx): Promise<void> | void;
  update(ctx: Ctx): void;
  setQuality?(ctx: Ctx): void;
  dispose?(): void;
}

// ---------- events ----------
export interface Events {
  'time': { ms: number; live: boolean }; 'camera': { mode: CameraMode }; 'station:approach': { stop: number; s: number }; 'station:arrive': { stop: number }; 'station:depart': { stop: number };
  'station:pass': { code: string; name: string }; 'feature:enter': RouteFeature; 'feature:exit': RouteFeature; 'interact': { id: string; value?: number | string | boolean }; 'horn': { kind: 'short' | 'long' | 'double' };
  'passing:train': { side: number }; 'quality': Quality; 'toast': { text: string }; 'sync': LiveFix; 'loading': { done: number; total: number; label: string }; 'select:train': { no: string }; 'view': { screen: 'map' | 'ride' }; 'photo': Record<string, never>;
}
export interface Bus { on<K extends keyof Events>(k: K, f: (e: Events[K]) => void): () => void; emit<K extends keyof Events>(k: K, e: Events[K]): void }
