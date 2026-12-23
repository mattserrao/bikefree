// Shaders built in the background, and nothing drawn before its own is ready.
//
// A program is built the first time a thing is drawn with it, and the page stands still meanwhile: seconds behind the
// loading screen, and a stutter each time something new turns up on a ride. The gate looks over the scene before each frame.
// What is new since the last one has its programs started at once, all together, so the driver can build them side by side
// (KHR_parallel_shader_compile), those for the shadows too. While loading nothing is drawn until `idle`. On the ride a new
// thing whose program isn't ready waits, unseen, the few frames it takes. One whose program is there already is drawn at once.
// Nothing here knows any map: whatever is in the scene is covered.
//
//   const gate = new ShaderGate(renderer, scene, { target: () => the target the scene is drawn into, before: () => dress what's new })
//   each frame, before drawing:  gate.frame(camera, holding)     holding: loading, nothing is drawn yet (so nothing is hidden)
//   gate.idle   every program asked for is ready
import { MeshDepthMaterial, FrontSide, BackSide, DoubleSide } from '../../../../vendor/three.js';

const SHADOW_SIDE = { [FrontSide]: BackSide, [BackSide]: FrontSide, [DoubleSide]: DoubleSide };   // (three's own rule for the shadow pass)
const DRAWN = (o) => o.isMesh || o.isPoints || o.isLine || o.isSprite, listOf = (m) => (Array.isArray(m) ? m : [m]);
/** A material, and whether it was changed. (three itself marks a see-through, two-sided one as changed each time it draws it: not that.) */
const mark = (m) => m.id * 131 + (m.transparent && m.side === DoubleSide && !m.forceSinglePass ? 0 : m.version);
/** How long (s) a thing may wait unseen before it is drawn whatever its program's state. */
const PATIENCE = 4;

export class ShaderGate {
  constructor(renderer, scene, { target = () => null, before = null, skip = (o) => o.userData.replaced } = {}) {
    Object.assign(this, { r: renderer, scene, target, before, skip }); this.seen = new WeakMap(); this.wait = new Map(); this.building = new Set(); this.sum = NaN; this.depth = new Map(); this.stats = { runs: 0, asked: 0, held: 0 };
  }
  get idle() { return this.runs2 > 0 && this.building.size === 0; }
  /** What the scene holds, as a number: things and their materials. Changes when anything is added, taken out or given another material. */
  _sum() { let h = 0, n = 0; const walk = (o) => { if (this.skip(o)) return; n++; const m = o.material; h = (Math.imul(h, 31) + o.id + (m ? (Array.isArray(m) ? m.reduce((a, q) => a + mark(q), 0) : mark(m)) : 0)) | 0; const c = o.children; for (let i = 0; i < c.length; i++) walk(c[i]); }; walk(this.scene); return h * 8192 + (n & 8191); }
  /** → true when the scene has changed since the last frame. */
  frame(camera, holding = false) {
    const now = performance.now(), sum = this._sum(), changed = sum !== this.sum;
    if (changed) { try { this.before?.(); } catch (e) { console.warn('shader gate:', e.message); } this.sum = this._sum(); this._ask(camera, holding, now); }
    for (const p of this.building) if (this._ready(p)) this.building.delete(p);
    for (const [o, w] of this.wait) if (w.programs.every((p) => !this.building.has(p)) || now - w.at > PATIENCE * 1000 || holding) { o.layers.mask = w.mask; this.wait.delete(o); }
    return changed;
  }
  _ready(p) { try { return p.isReady(); } catch { return true; } }
  /** The material three draws a thing's shadow with, dressed as its shadow pass will dress it (WebGLShadowMap getDepthMaterial). */
  _depthFor(o, m) {
    const side = m.shadowSide ?? SHADOW_SIDE[m.side], cut = m.alphaToCoverage ? .5 : m.alphaTest; let d = o.customDepthMaterial;
    if (!d) { const k = `${side}|${cut > 0 ? 1 : 0}|${m.map ? m.map.channel + 1 : 0}|${m.alphaMap ? m.alphaMap.channel + 1 : 0}`; d = this.depth.get(k); if (!d) this.depth.set(k, d = new MeshDepthMaterial()); }
    d.side = side; d.alphaTest = cut; d.map = m.map ?? null; d.alphaMap = m.alphaMap ?? null; return d;
  }
  _ask(camera, holding, now) {
    const R = this.r, fresh = [], shade = []; const walk = (o) => { if (this.skip(o)) return; if (DRAWN(o) && o.material) { const key = listOf(o.material).reduce((a, m) => a * 31 + mark(m), o.geometry?.id && o.castShadow ? 1 : 0); if (this.seen.get(o) !== key) { this.seen.set(o, key); fresh.push(o); if (o.castShadow) for (const m of listOf(o.material)) shade.push([o, m]); } } for (const c of o.children) walk(c); }; walk(this.scene); this.runs2 = (this.runs2 || 0) + 1; if (!fresh.length) return;
    this.stats.runs++; const prev = R.getRenderTarget(), from = new Map(), note = (o, m) => { const p = R.properties.get(m).currentProgram; if (!p || this._ready(p)) return; if (!this.building.has(p)) { this.building.add(p); this.stats.asked++; } if (!from.has(o)) from.set(o, []); from.get(o).push(p); };
    // (a thing is never made another's prototype here: that alone made walking the scene five times slower)
    // (compile() takes anything it can walk through: the new things alone, under the whole scene's light)
    const some = (each) => ({ isScene: true, traverseVisible() {}, traverse: each });
    try {
      R.setRenderTarget(this.target()); R.compile(some((f) => { for (const o of fresh) { f(o); for (const m of listOf(o.material)) note(o, m); } }), camera, this.scene);
      if (R.shadowMap.enabled && shade.length) R.compile(some((f) => { for (const [o, m] of shade) { const d = this._depthFor(o, m), was = o.material; o.material = d; try { f(o); } finally { o.material = was; } note(o, d); } }), camera, this.scene);
    } catch (e) { if (!this.told) { this.told = true; console.warn('shader gate:', e.message); } } finally { R.setRenderTarget(prev); }
    if (!holding) for (const [o, programs] of from) if (!this.wait.has(o) && o.layers.mask) { this.wait.set(o, { mask: o.layers.mask, programs, at: now }); o.layers.mask = 0; this.stats.held++; }
  }
  dispose() { for (const [o, w] of this.wait) o.layers.mask = w.mask; this.wait.clear(); this.building.clear(); for (const d of this.depth.values()) d.dispose(); this.depth.clear(); }
}

/** Materials drawn on a full-screen sheet (post passes): their programs started ahead. toScreen: those that draw to the canvas itself. */
export function buildAhead(renderer, scene, camera, mesh, materials, target = null) {
  const prev = renderer.getRenderTarget(), out = []; try { renderer.setRenderTarget(target); renderer.compile({ isScene: true, traverseVisible() {}, traverse(f) { for (const m of materials) { const was = mesh.material; mesh.material = m; try { f(mesh); } finally { mesh.material = was; } const p = renderer.properties.get(m).currentProgram; if (p) out.push(p); } } }, camera, scene); } finally { renderer.setRenderTarget(prev); }
  return { get ready() { return out.every((p) => p.isReady()); }, wait: () => new Promise((ok) => { const t0 = performance.now(), look = () => (out.every((p) => p.isReady()) || performance.now() - t0 > 20000 ? ok() : setTimeout(look, 8)); look(); }) };
}
