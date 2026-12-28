// The render core (fidelity plan, step 0): one place where every world (graph maps, route scenes, Endless) gets its
// renderer, its quality tier, its adaptive resolution and its GPU timing. The backend swap (step 1) happens here.
//
//   TIERS                      the one tier table (pixel ratio, MSAA, shadows, shadow map) — Phone (low), Balanced,
//                              High, Ultra
//   createRenderer(opts)       a configured renderer on the container (sRGB out, Neutral tone mapping, high-performance GPU)
//   QualityGovernor            drops render scale 1 → 0.7 when frames run long, then asks the world for less
//                              vegetation, then a shorter shadow reach; climbs back when there's headroom
//   GpuTimer                   GPU ms per named pass (EXT_disjoint_timer_query_webgl2 where there is one)
//   watchDeviceLoss(r, fn)     the GPU was reset (context lost): fn() rebuilds
//   snapShadowBox(...)         a live shadow box's centre on whole texels of its map (no shimmer as it follows)
//   teardownWorld(r, scene)    a world's last step: what's left in its scene, the figures' shared caches, the renderer
//                              and its WebGL context
import * as THREE from '../../vendor/three.js';
import { patchShader } from './toolbox/core/shader-patch.js';
import { disposeCarGeometries } from './toolbox/life/figures/cars.js';

// [pixel reads, 4 Dec] (user: "How can we reduce the pixel reads?") a shadow with radius 0 takes one hardware-filtered
// read (the comparison sampler's own 2×2 bilinear PCF), not the five-tap disk: Balanced and lower set the sun's radius
// to 0 (shadowRadiusFor). Inside the live shadow box only; High and Ultra keep the soft disk.
THREE.ShaderChunk.shadowmap_pars_fragment = patchShader(THREE.ShaderChunk.shadowmap_pars_fragment,
  'if ( frustumTest ) {\n\t\t\t\tvec2 texelSize = vec2( 1.0 ) / shadowMapSize;\n\t\t\t\tvec2 radius = shadowRadius * texelSize;\n\t\t\t\tfloat phi',
  'if ( frustumTest && shadowRadius <= 0.0 ) {\n\t\t\t\tshadow = texture( shadowMap, shadowCoord.xyz );\n\t\t\t} else ', 'before');
// ([pixel reads, High/Ultra 4 Dec] the soft filter with fewer taps than three's five: each tap is already a hardware 2×2
//  filter — 4 Dec three taps on a per-pixel-turned disk; 7 Dec four on a fixed grid, below)
{
  const five = [0, 1, 2, 3, 4].map((i) => `texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( ${i}, 5, phi ) * radius, shadowCoord.z ) )`);
  const src = THREE.ShaderChunk.shadowmap_pars_fragment, from = `shadow = (\n\t\t\t\t\t${five.join(' +\n\t\t\t\t\t')}\n\t\t\t\t) * 0.2;`;
  // ([7 Dec] user: "the bike riders shadow is pixelated and jittering") four taps on a fixed rotated grid, not a disk
  // turned by a per-pixel noise: that noise crawled as the camera moved and under the TAA's sub-pixel jitter. Each tap
  // still a hardware 2×2 filter: a smooth edge that holds still
  const RG = [[-.125, -.375], [.375, -.125], [.125, .375], [-.375, .125]];
  const four = RG.map(([x, y]) => `texture( shadowMap, vec3( shadowCoord.xy + vec2( ${(x * 2).toFixed(3)}, ${(y * 2).toFixed(3)} ) * radius, shadowCoord.z ) )`);
  THREE.ShaderChunk.shadowmap_pars_fragment = patchShader(src, from, `shadow = ( ${four.join(' + ')} ) * 0.25;`, 'replace');
}
// [performance test, 28 Dec 2026] The sun's two shadow maps looked up without three's loop, and with the depth map's one level named
// (it has no others). The same taps at the same places and the same mix of the two, but on Apple's M4 the loop and the unnamed level
// took a third of a frame (Mount Olympus, High: 21.1 → 14.2 ms).
{
  const lod = (src) => src.replace(/texture\( shadowMap, (vec3\( shadowCoord\.xy \+ vec2\( [-\d.]+, [-\d.]+ \) \* radius, shadowCoord\.z \)|shadowCoord\.xyz) \)/g, 'textureLod( shadowMap, $1, 0.0 )');
  const src = lod(THREE.ShaderChunk.shadowmap_pars_fragment), a = src.indexOf('for ( int i = SUN_LIGHT_CASCADES - 1; i >= 0; i -- ) {'), b = src.indexOf('return shadow;', a);
  if (a < 0 || b < 0 || !src.includes('textureLod( shadowMap, shadowCoord.xyz, 0.0 )')) throw new Error('render-core: three\'s sun shadow lookup has changed');
  const one = (i) => `{ vec4 cascade = sunShadowCascade[ cascadeOffset + ${i} ]; if ( viewDepth >= cascade.x && viewDepth < cascade.y ) shadow = mix( getShadow( shadowMap, sunLightShadow.shadowMapSize, sunLightShadow.shadowIntensity, sunLightShadow.shadowBias, sunLightShadow.shadowRadius, sunShadowMatrix[ cascadeOffset + ${i} ] * shadowWorldPosition ), shadow, smoothstep( cascade.z, cascade.y, viewDepth ) ); }`;
  THREE.ShaderChunk.shadowmap_pars_fragment = `${src.slice(0, a)}\n#if SUN_LIGHT_CASCADES == 2\n${one(1)}\n${one(0)}\n#else\n${src.slice(a, b)}\n#endif\n${src.slice(b)}`;
}
/** [pixel reads] The sun shadow's PCF radius for a level (0: one read). */
export const shadowRadiusFor = (key, soft) => (key === 'high' ? soft : 0);
import { disposeAnimalGeometries } from './toolbox/life/figures/animals.js';
import { disposeVehicleGeometries } from './toolbox/life/figures/vehicles.js';
import { disposeRiderAssets } from './rider.js';
import { MOBILE } from './graph/device.js';

export * from './tiers.js';
import { TIERS, TIER_KEYS, tierOf, tierAtLeast, pixelRatioFor, PHONE_FLOOR } from './tiers.js';

/** [render wave 3, S7] The cut-out cards (alpha-tested or alpha-to-coverage: tree impostors and leaf clusters, grass and
 *  crop cards) drawn after everything solid (renderOrder 1): the solid scenery's depth is down first, so the cards'
 *  hidden fragments are rejected before their shader runs — a discarding shader otherwise keeps a tile GPU (Apple's)
 *  from culling what's behind it. Cheap: call every second or so; new meshes are caught on the next call. */
export function cutoutsLast(scene) {
  scene.traverse((o) => {
    if (!o.isMesh || o.renderOrder !== 0) return;
    const m = Array.isArray(o.material) ? o.material[0] : o.material;
    if (m && !m.transparent && (m.alphaTest > 0 || m.alphaToCoverage || m.userData?.cutout)) o.renderOrder = 1;
  });
}

/** [render wave 3, S10] The post targets' MSAA samples at a pixel ratio: 2× where pixels are already tiny (≥ 2 device
 *  pixels per CSS pixel — a Retina screen at High): the edges look the same, the 4-sample HDR colour and depth targets
 *  (~250 MB at 2880 × 1800) halve. */
export function msaaFor(pixelRatio, base = 4) { return base > 2 && pixelRatio >= 2 ? 2 : base; }

const SHADER_ERRORS = (() => { try { const q = new URLSearchParams(globalThis.location?.search || '').get('shaderErrors'); return q == null ? !!globalThis.navigator?.webdriver : q !== '0'; } catch { return false; } })();
/**
 * A renderer for a world, prepended to its container as the world canvas.
 * opts: { container, quality, antialias?, postMSAA?, reversedDepth?, logDepth? }
 * postMSAA: the canvas has no MSAA but every frame is drawn through a multisampled post target ([render wave 1, S1]).
 * `renderer.bfMSAA` then says whether frames are multisampled (alpha to coverage reads it, not the canvas's own samples).
 */
export function createRenderer({ container, quality = 'balanced', antialias, postMSAA = false, reversedDepth = false, logDepth = false }) {
  const tier = tierOf(quality);
  const renderer = new THREE.WebGLRenderer({
    antialias: MOBILE || (antialias ?? tier.antialias), powerPreference: 'high-performance',
    ...(reversedDepth ? { reversedDepthBuffer: true } : {}), ...(logDepth ? { logarithmicDepthBuffer: true } : {}),
  });
  // ([mobile quality] a phone's canvas is always multisampled — no post pass to smooth the edges, and its tiles do it cheaply —
  //  but its cut-outs keep the plain alpha test: iPhones dither alpha to coverage, so bfMSAA stays what the caller asked)
  renderer.bfMSAA = !!(antialias ?? tier.antialias) || !!postMSAA;
  // [fidelity2] frames resolved by the post pass's TAA (pipeline.js: desktops, not Light): cut-outs then use a temporal
  // stochastic edge (a hashed coverage that changes every frame) the TAA blends soft — what alpha to coverage did under MSAA
  const UAx = globalThis.navigator?.userAgent || '', touch = /iPhone|iPad|iPod|Android|Mobile/.test(UAx) || (/Macintosh/.test(UAx) && (globalThis.navigator?.maxTouchPoints || 0) > 1);
  renderer.bfTAA = !touch && quality !== 'low';
  renderer.setPixelRatio(pixelRatioFor(quality));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  // [perf pass 3] asking a program for its log waits until the driver has built it: only for the tools, or ?shaderErrors=1
  renderer.debug.checkShaderErrors = SHADER_ERRORS;
  renderer.toneMapping = toneMappingFor();
  if (container) { container.prepend(renderer.domElement); renderer.domElement.className = 'world-canvas'; }
  return renderer;
}

/** [render wave 1, V2] the tone mapping: Khronos PBR Neutral (user, 29 Nov: "Use neutral", from the look test);
 *  `?tone=aces` or `?tone=agx` in the address tries ACES Filmic (the old default) or AgX for a side-by-side. */
export function toneMappingFor(key = (() => { try { return new URLSearchParams(globalThis.location?.search || '').get('tone'); } catch { return null; } })()) {
  return key === 'agx' ? THREE.AgXToneMapping : key === 'aces' ? THREE.ACESFilmicToneMapping : THREE.NeutralToneMapping;
}

/** The GPU was reset: fn(event) (the browser restores the context; the caller rebuilds its world). */
export function watchDeviceLoss(renderer, fn) {
  const el = renderer.domElement, h = (e) => { e.preventDefault?.(); fn(e); };
  el.addEventListener('webglcontextlost', h);
  return () => el.removeEventListener('webglcontextlost', h);
}

/**
 * [review 27 Nov] A directional light's shadow box centred near `target`, moved only in whole texels of its map
 * (2·span / mapSize m) across the light's view, so the shadow edges don't crawl as the box follows the rider. The
 * axes are the shadow camera's own (three's lookAt from the sun with +Y up: right = Y × d, up = d × right). Writes
 * the snapped centre to `out` (default: target) and returns it. As world.js _placeShadows.
 */
const _sr = new THREE.Vector3(), _su = new THREE.Vector3();
export function snapShadowBox(target, sunDir, span, mapSize, out = target) {
  const right = _sr.set(0, 1, 0).cross(sunDir);
  if (right.lengthSq() < 1e-6) right.set(1, 0, 0);
  right.normalize();
  const up = _su.copy(sunDir).cross(right).normalize(), texel = (2 * span) / mapSize;
  const a = Math.round(target.dot(right) / texel) * texel, b = Math.round(target.dot(up) / texel) * texel, c = target.dot(sunDir);
  return out.copy(right).multiplyScalar(a).addScaledVector(up, b).addScaledVector(sunDir, c);
}

/** Every texture a material holds (its maps, and textures in its uniforms). */
function texturesOf(m) {
  const out = [];
  for (const v of Object.values(m)) if (v?.isTexture) out.push(v);
  for (const u of Object.values(m.uniforms || {})) if (u?.value?.isTexture) out.push(u.value);
  return out;
}

/**
 * [review 27 Nov] A world's last step (graph maps, route scenes, Endless), after its own parts' dispose(): whatever is
 * still in the scene — geometry, materials and their textures — then the figures' shared geometry caches (cars,
 * vehicles, animals, the rider's model: built for this renderer, cleared so the next world builds its own), then the
 * renderer and its WebGL context (forceContextLoss: the browser frees the GPU memory now, not at some later GC —
 * a phone that rides two maps in a row ran out of it), and its canvas.
 */
export function teardownWorld(renderer, scene) {
  scene?.traverse((o) => {
    o.geometry?.dispose?.();
    if (o.material) for (const m of [].concat(o.material)) { for (const t of texturesOf(m)) t.dispose(); m.dispose?.(); }
    o.skeleton?.dispose?.();
  });
  if (scene) { scene.environment = null; if (scene.background?.isTexture) scene.background.dispose(); }
  for (const f of [disposeCarGeometries, disposeVehicleGeometries, disposeAnimalGeometries, disposeRiderAssets]) { try { f(); } catch { /* (a cache never built) */ } }
  if (!renderer) return;
  renderer.dispose();
  try { renderer.forceContextLoss(); } catch { /* (already lost) */ }
  renderer.domElement?.remove();
}

/** Automation (headless snapshots, QC): no adaptive changes, so frames are comparable run to run. */
const AUTOMATED = (() => { try { return !!globalThis.navigator?.webdriver; } catch { return false; } })();

/**
 * Adaptive quality. Feed it each frame's time and it walks one ladder, a few seconds between moves:
 *   level 0  full resolution
 *   1..5     render scale 0.9, 0.8, 0.7, 0.6, 0.5 ([res, 4 Dec] user: "auto resolution drop to 50%" — was 0.7 at most)
 *   6        + a nearer horizon (fewer tiles, less vegetation: onLevel; HORIZON_LEVEL)
 *   7        + a shorter shadow reach
 * setForced(scale): [res, 4 Dec] (user: "allow forced resolution selection … toggle to disable auto-resolution") a fixed
 * render scale, the ladder off; setForced(null) gives it back.
 * Two kinds of sample:
 *   work time (the GPU timer's ms per frame): down past 85 % of the budget, up below 60 %
 *   frame interval (no timer: vsync quantises it, so it reads ~the budget when all is well): down when frames are
 *   missed (the average past 120 % of the budget), up again after 15 s of steady frames
 * The budget is the tier's frame time, or the frame-rate cap's (setTarget: the battery saver's 30 fps).
 */
export const RES_LADDER = [1, .9, .8, .7, .6, .5, .5, .5];
export const HORIZON_LEVEL = 6;
/** The resolutions the More graphics menu offers when auto resolution is off. */
export const RES_CHOICES = [2, 1.75, 1.5, 1.25, 1, .9, .8, .7, .6, .5];   // ([res, 14 Dec] above 1: only up to the screen's own pixels, pause-graphics.js resOptions)
export class QualityGovernor {
  constructor({ quality = 'balanced', onScale = () => {}, onLevel = () => {}, enabled = !AUTOMATED, floor = MOBILE ? PHONE_FLOOR : 0 } = {}) {
    this.floor = floor;   // ([mobile quality] the lowest render scale the ladder goes to)
    this.tierMs = tierOf(quality).frameMs; this.capMs = 0; this.onScale = onScale; this.onLevel = onLevel; this.enabled = enabled;
    this.level = 0; this.avg = 0; this.since = 0; this.frames = 0;
    // [flash fix 27 Nov] how long a level must hold before the next step back up is tried (s). From the frame interval
    // a 60 Hz display shows 16.7 ms whenever the GPU keeps up, so a device just short of 60 fps at full resolution
    // stepped down, held, stepped back up 15 s later, missed frames, stepped down 3 s after that — a resolution change
    // (a canvas resize: a blank frame, a blur) every ~18 s for the whole ride. A retry that fails soon waits 4× longer.
    this.hold = 15; this._betterAt = -Infinity; this.t = 0;
  }
  get budget() { return Math.max(this.tierMs, this.capMs); }
  get scale() { return this.forced ?? Math.max(this.floor, RES_LADDER[this.level]); }
  /** A fixed render scale (0.5 up; above 1 to the screen's pixels), or null: the ladder decides. Calls onScale when the scale changes. */
  setForced(scale) {
    const f = scale == null || !(scale > 0) ? null : Math.max(.5, Math.min(4, +scale));   // ([res, 14 Dec] above 1: the screen's own pixels cap it, pixelRatioFor)
    if (f === (this.forced ?? null)) return;
    const was = this.scale, level = this.level;
    this.forced = f;
    if (f != null) { this.level = 0; this.since = 0; this.frames = 0; }   // (the ladder starts again from the top when given back)
    if (this.scale !== was) this.onScale(this.scale);
    if (this.level !== level) this.onLevel(this.level);
  }
  setQuality(quality) { this.tierMs = tierOf(quality).frameMs; }
  /** A frame-rate cap (fps; 0: none): the interval the frames are meant to take. */
  setTarget(fps) { this.capMs = fps > 0 ? 1000 / fps : 0; }
  /** ms: this frame's time; dt: seconds since the last call; interval: ms is the frame interval, not work time. */
  sample(ms, dt, interval = false) {
    if (!this.enabled || this.forced != null || !(ms > 0) || ms > 500) return;   // (a stall — a tab switch, a load — says nothing)
    this.frames++; this.since += dt; this.t += dt;
    this.avg = this.frames < 10 ? ms : this.avg * .95 + ms * .05;
    if (this.since < 3) return;
    const b = this.budget;
    let next = this.level;
    if (interval) {
      if (this.avg > b * 1.2 && this.level < RES_LADDER.length - 1) next++;
      else if (this.avg < b * 1.08 && this.level > 0 && this.since > this.hold) next--;
    } else if (this.avg > b * .85 && this.level < RES_LADDER.length - 1) next++;
    else if (this.avg < b * .6 && this.level > 0 && this.since > this.hold / 5) next--;   // (3 s, longer after failed retries)
    if (next === this.level) return;
    if (next > this.level && this.t - this._betterAt < 30) this.hold = Math.min(600, this.hold * 4);   // (the last step back to sharper didn't hold)
    if (next < this.level) this._betterAt = this.t;
    const scaled = this.scale; this.level = next; this.since = 0;
    if (this.scale !== scaled) this.onScale(this.scale);
    this.onLevel(this.level);
  }
}

/** GPU ms per named pass where the timer query extension exists (desktop Chrome); otherwise nothing is recorded. */
export class GpuTimer {
  constructor(renderer) {
    const gl = renderer.getContext?.();
    this.gl = gl; this.ext = gl?.getExtension?.('EXT_disjoint_timer_query_webgl2') || null;
    this.pending = []; this.ms = {}; this.open = null;
    this.inflated = false; this._iv = 0; this._n = 0;
  }
  get available() { return !!this.ext; }
  /**
   * ([8 Dec] perf, user's Mac — Apple M4, ANGLE's Metal backend) The frame's GPU time when it can be believed, else null
   * (the caller then goes by the frame interval). On Metal the timer spans the frame's command buffers from first to last,
   * the gaps while the CPU still records included: it read ~28 ms for a frame the GPU finished in ~13, and the governor,
   * taking that for an overloaded GPU, had dropped the ride to half resolution. A GPU's own time can't run longer than
   * the frames come — a GPU that's the bottleneck sets the interval — so a timer that reads well past the interval for
   * two seconds running is counting something else: it's set aside for the rest of the session.
   * intervalMs: the time since the last frame.
   */
  frameMs(intervalMs) {
    const g = this.ms.frame;
    if (g == null || this.inflated) return null;
    if (intervalMs > 0 && intervalMs < 250) {
      this._iv = this._n ? this._iv * .95 + intervalMs * .05 : intervalMs;
      this._over = (this._over || 0) * .95 + (g > this._iv * 1.15 ? .05 : 0);
      if (++this._n > 120 && this._over > .9) { this.inflated = true; return null; }
    }
    return g;
  }
  begin(name) {
    if (!this.ext || this.open) return;
    const q = this.gl.createQuery(); this.gl.beginQuery(this.ext.TIME_ELAPSED_EXT, q); this.open = { name, q };
  }
  end() {
    if (!this.open) return;
    this.gl.endQuery(this.ext.TIME_ELAPSED_EXT); this.pending.push(this.open); this.open = null;
  }
  /** Collect finished queries (call once a frame); smoothed ms per pass in this.ms. */
  poll() {
    if (!this.ext) return this.ms;
    const gl = this.gl, disjoint = gl.getParameter(this.ext.GPU_DISJOINT_EXT);
    this.pending = this.pending.filter(({ name, q }) => {
      if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) return true;
      if (!disjoint) { const ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; this.ms[name] = this.ms[name] == null ? ms : this.ms[name] * .9 + ms * .1; }
      gl.deleteQuery(q); return false;
    });
    return this.ms;
  }
}
